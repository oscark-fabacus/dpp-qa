#!/usr/bin/env bash
set -e

. .xc_props

rm -rf build
mkdir -p build/package

./venv/bin/pip install --platform manylinux2014_aarch64 \
    --target=build/package --implementation cp \
    --python-version $_PYTHON_VERSION --only-binary=:all: \
    --upgrade -r requirements.txt

cd function
zip -r ../build/upload.zip .

cd ../build/package
zip -r ../upload.zip .

aws lambda update-function-code --function-name $_FUNCTION_NAME --zip-file fileb://../upload.zip
