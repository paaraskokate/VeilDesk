# VeilDesk

VeilDesk is a local text redaction tool. Paste a support ticket, loan enquiry or other short note, scan it for four common identifier formats, and review the edited copy before you share it.

Open **index.html** in a modern browser to try the fictional sample. No account, API key, server or package installation is needed for this mode.

## Example

Input

```text
Email demo@example.org or call +91 90000 00000.
PAN on file is ABCDE1234F. Reference ID 0000 0000 0000.
```

Output with **Replace with labels**

```text
Email <EMAIL> or call <MOBILE>.
PAN on file is <PAN>. Reference ID <ID>.
```

The dashboard counts four matches in this example. Counts reflect occurrences, so two copies of the same address count twice.

## Using the studio

1. Select **Clear** to remove the sample and paste up to 12,000 characters of plain text.
2. Select **Scan text**. Review the category totals and compare the source with the preview.
3. Choose **Replace with labels** to preserve the type of each match, **Mask with blocks** to replace each with six solid blocks, or **Remove matches** to delete the matched text.
4. Check the remaining text for identifying details. Edit the source and rescan if necessary. Changing the input clears the previous preview.
5. Use **Copy** or **Save TXT** to export the preview. If clipboard access is unavailable, select and copy the preview manually.

## What gets detected

| Label | Pattern | Important limit |
| --- | --- | --- |
| EMAIL | Common addresses with a dotted domain | Some valid address formats are missed |
| MOBILE | Indian mobile formats starting with 6–9, including common +91 forms | Other countries and unusual spacing may be missed |
| PAN | Five letters, four digits, one letter | Format only, no identity verification |
| ID | Twelve digits, optionally grouped into fours | Can include ordinary reference numbers |

A continuous 12-digit value starting with 91 followed by an Indian mobile pattern is treated as a phone number. Results can vary between browser and Python regular expressions, especially for Unicode text.

## How it works

| Mode | Detection | Replacement |
| --- | --- | --- |
| Open index.html directly | JavaScript patterns in the browser | JavaScript string replacement |
| Run studio.py | Python patterns on the local server | Presidio Anonymizer |

Both paths render the result as text. The Python path converts match positions into recognizer results and applies the selected operator. It uses the anonymizer only. It does not load an NLP model or run Presidio Analyzer.

## Optional Python setup

Use Python 3.11–3.14. From the repository directory on Windows PowerShell, run

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe test_studio.py
.\Start.cmd
```

Substitute your installed Python version if needed. On macOS or Linux, run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python test_studio.py
.venv/bin/python studio.py
```

Open http://127.0.0.1:8794/ if the browser does not launch. Keep the terminal open and press Ctrl+C to stop the server. If port 8794 is unavailable, open index.html directly for browser mode.

## Tests

The six Python checks cover label substitution, fixed-width masking, removal, unchanged text, Unicode offsets and adjacent mobile numbers. For a browser smoke test, load the sample and verify that each category has one match. Switch between modes and edit the source to check that stale output disappears.

## Privacy and limitations

Use synthetic data for demonstrations. In file mode the scan runs in the browser. In server mode the browser sends text to the loopback address. The app does not save a scan history. Clipboard content, saved files, browser session recovery and extensions may retain information.

Names, postal addresses, dates and contextual clues can remain visible. These checks can miss real identifiers and flag harmless strings. Review every export. This tool cannot certify anonymization or regulatory compliance. It handles plain text only.

## Project development

The goal is to check a short note before sharing it without sending the text to a hosted service. The project keeps the browser version usable on its own and includes a Python option for experimenting with a dedicated anonymization library.

I used AI assistance to implement the interface, detection rules and Python integration, write the tests and prepare this documentation.

## Credits

The optional Python backend uses [Presidio Anonymizer](https://github.com/data-privacy-stack/presidio/tree/main/presidio-anonymizer), distributed under the [MIT license](https://github.com/data-privacy-stack/presidio/blob/main/LICENSE). Copyright (c) Presidio Contributors. VeilDesk provides the interface, pattern rules, preview, export and local server integration.


