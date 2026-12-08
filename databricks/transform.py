"""Databricks notebook or spark-submit script; configure authorized paths."""
import argparse
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import StructType, StructField, StringType

def transform(spark, raw_path, output_path):
    names=['transaction_id','transaction_date','customer_id','amount_cents','status','channel']
    schema=StructType([StructField(n,StringType()) for n in names])
    raw=spark.read.option('header',True).schema(schema).csv([f'{raw_path}/{c}.csv' for c in ('upi','card','bank')])
    customers=(spark.read.option('header',True).csv(f'{raw_path}/customers.csv')
               .select(F.expr('try_cast(customer_id as bigint)').alias('customer_id'),'segment'))
    typed=raw.select(*[F.expr(f'try_cast({n} as bigint)').alias(n) if n in ('transaction_id','customer_id','amount_cents') else F.expr('try_cast(transaction_date as date)').alias(n) if n=='transaction_date' else F.upper(F.trim(n)).alias(n) for n in names])
    joined=typed.join(customers,'customer_id','left')
    ok=F.coalesce((F.col('transaction_id')>0)&F.col('transaction_date').isNotNull()&(F.col('amount_cents')>0)&F.col('segment').isNotNull()&F.col('status').isin('SUCCESS','FAILED')&F.col('channel').isin('UPI','CARD','BANK'),F.lit(False))
    accepted=joined.filter(ok).select(*names).dropDuplicates().cache()
    invalid=joined.filter(~ok)
    if accepted.groupBy('transaction_id').count().filter('count > 1').limit(1).count():
        raise ValueError('Conflicting transaction IDs')
    total, valid_count, invalid_count=raw.count(),accepted.count(),invalid.count()
    duplicates=total-valid_count-invalid_count
    assert duplicates>=0 and valid_count>0
    accepted.write.mode('overwrite').parquet(f'{output_path}/transactions')
    customers.write.mode('overwrite').parquet(f'{output_path}/customers')
    invalid.write.mode('overwrite').parquet(f'{output_path}/invalid')
    print({'raw':total,'accepted':valid_count,'invalid':invalid_count,'duplicates':duplicates})
    accepted.unpersist()

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--raw',required=True); p.add_argument('--output',required=True); args=p.parse_args()
    spark=SparkSession.builder.appName('FinancialETL').getOrCreate()
    try: transform(spark,args.raw,args.output)
    finally: spark.stop()
