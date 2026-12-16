"""Pagination patterns: manual and auto-paging."""

from triggerdev import Client

client = Client()

# Manual pagination: iterate one page at a time
page = client.runs.list(page_size=20)
for run in page:
    print(f"  {run.id}: {run.status}")

# Check if there are more pages
if page.has_next_page():
    next_page = page.get_next_page()
    for run in next_page:
        print(f"  {run.id}: {run.status}")

# Auto-paging: iterate through all pages automatically
for run in client.runs.list(page_size=50).auto_paging_iter():
    print(f"  {run.id}: {run.status}")

client.close()
