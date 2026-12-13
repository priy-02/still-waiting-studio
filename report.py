"""Example: python report.py weekly_change > weekly.csv"""
import argparse
import csv
import sys
from contextlib import closing

import app


def main():
    reports = {path.stem: path for path in (app.ROOT/'reports').glob('*.sql')}
    parser = argparse.ArgumentParser(description='Export a Still Waiting report to stdout')
    parser.add_argument('report', choices=sorted(reports))
    args = parser.parse_args()
    app.initialize()
    with closing(app.connect()) as db:
        db.execute('PRAGMA query_only = ON')
        rows = db.execute(reports[args.report].read_text(encoding='utf-8'))
        writer = csv.writer(sys.stdout, lineterminator='\n')
        writer.writerow([column[0] for column in rows.description])
        writer.writerows(rows)


if __name__ == '__main__':
    main()
