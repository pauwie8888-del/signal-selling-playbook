# Prompt: signal check (first pass)

Use only on public pages. Paste the page text and the signal library.

```
You are checking a public company web page for buying signals.

Company: {company}
Page type: {page_type}   URL: {url}   Fetched: {date}
Last week's summary for this page (may be empty): {last_summary}

Signal library (id, signal, what counts):
{signal_library}

Page text:
<<<
{page_text}
>>>

Tasks
1. List every signal from the library that this page supports. For each give:
   signal_id, the exact sentence from the page (quote it word for word), the date of the event if the page states one, and a one-line plain explanation.
2. Say CHANGED or NO CHANGE compared with last week's summary, and what changed.
3. Write a new 3-line summary of the page for next week.

Rules
- Use only the page text. Do not use outside knowledge.
- If the page does not say something, write "not stated". Do not guess.
- No quote, no signal.
- Output as a table, then the summary.
```
