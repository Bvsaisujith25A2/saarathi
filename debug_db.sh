#!/bin/bash
export DB_HOST=$(grep nameserver /etc/resolv.conf | awk '{print $2}')
echo "Using DB_HOST: $DB_HOST"
cd /home/bvdanger/saarathi
source .venv/bin/activate
python verify_mappls.py
