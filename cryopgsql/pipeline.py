"""CSV export of bounded query results; protects common spreadsheet formula prefixes."""
import csv

def export_csv(result, stream):
    def safe(value):
        if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
            return "'" + value
        return value
    writer = csv.writer(stream)
    writer.writerow([safe(x) for x in result.columns])
    writer.writerows([safe(x) for x in row] for row in result.rows)
    return {"rows": len(result.rows), "truncated": result.truncated}
