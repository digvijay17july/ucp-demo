#!/bin/bash
set -e

cd /app/server

# Initialize database if it doesn't exist
if [ ! -f /tmp/ucp_test/products.db ]; then
    echo "Initializing database..."
    uv run import_csv.py \
        --products_db_path=/tmp/ucp_test/products.db \
        --transactions_db_path=/tmp/ucp_test/transactions.db \
        --data_dir=/app/test_data/flower_shop
fi

# Start the server
echo "Starting UCP server on port 8182..."
exec uv run server.py \
    --products_db_path=/tmp/ucp_test/products.db \
    --transactions_db_path=/tmp/ucp_test/transactions.db \
    --port=8182
