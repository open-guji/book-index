#!/usr/bin/env python3
"""民国第二轮并条批 v01：复用 dedup-confirmed-163/apply_batch.py，署名改「A11-精整民国R2」。用法：apply.py <batch.json> [--apply]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'dedup-confirmed-163'))
import apply_batch  # noqa: E402
apply_batch.BY = 'A11-精整民国R2'
if __name__ == '__main__':
    apply_batch.main()
