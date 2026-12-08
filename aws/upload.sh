#!/usr/bin/env bash
set -euo pipefail
: "${BUCKET:?Set BUCKET to your private S3 bucket name}"
aws s3 sync output/raw/ "s3://$BUCKET/raw/" --sse AES256 --only-show-errors
