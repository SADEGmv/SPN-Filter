# SPN-Filter

A small Python command-line tool that formats ten-digit phone numbers and counts duplicates during a single session.

## Run locally

Download the repository or clone it, then open a terminal in its folder. With Python 3 installed, run:

```text
python SPN_Filter.py
```

On Windows, you can also run `py SPN_Filter.py` if you use the Python launcher. The script uses Python's standard library.

## Example

Enter `(202) 555-0101`, then `202-555-0101`, then `exit`. Both inputs count toward the same number. The output file contains:

```text
1. 202-555-0101 (entry count: 2)
```

This example uses a fictional phone number. Enter ten digits, with optional spaces, parentheses, or hyphens. Full international numbers with a country code are outside the script's intended input format.

## Output and limits

The script writes `phone_numbers.txt` in the folder where you run the command. **Each run starts with an empty list and can overwrite an existing output file, even if you immediately exit.** Use a separate working folder for testing and keep a copy of any output you want to retain.

Phone numbers are stored as plain text. Use fictional numbers in public examples and bug reports.

Started from the [PyHub template](https://github.com/SADEGmv/PyHub). Licensed under [MPL-2.0](LICENSE).

## فارسی

ابزار سادهٔ پایتون برای قالب‌بندی شماره‌های ده‌رقمی و شمارش شماره‌های تکراری در همان اجرا. خروجی در فایل متنی ذخیره می‌شود و اجرای دوباره می‌تواند فایل قبلی را بازنویسی کند.
