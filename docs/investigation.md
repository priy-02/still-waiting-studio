# Why did the queue double?

At the end of 22 November there were 12 open tickets. A week later there were 24. The event log gives us a way to check that increase independently of the chart.

| Team | Start | New | Reopened | Closed | End |
| --- | ---: | ---: | ---: | ---: | ---: |
| Billing | 6 | 21 | 11 | 19 | 19 |
| Account access | 3 | 11 | 2 | 13 | 3 |
| Technical support | 3 | 17 | 3 | 21 | 2 |
| Total | 12 | 49 | 16 | 53 | 24 |

Billing accounts for 13 additional open tickets. Technical support cleared one more than it received, which brings the net increase down to 12. Reopenings warrant attention because they added 11 Billing events that a simple count of incoming tickets would miss.

Of 17 customers waiting for a reply, 15 were in Billing. Start with #1119 and #1191, both waiting 59 full hours. Review the original closure reasons before attributing the increase to staffing or refund policy. The synthetic data cannot establish a cause.

Run `python report.py movement` for the weekly flows and `python report.py balance` for the independent lifecycle check. Every mismatch should be zero.
