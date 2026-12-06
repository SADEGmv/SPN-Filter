# SPN-Filter

A small Python command-line tool that formats ten-digit phone numbers and counts duplicates across runs.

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

This example uses a fictional phone number and assumes an empty working folder. Enter ten digits, with optional spaces, parentheses, or hyphens. Full international numbers with a country code are outside the script's intended input format.

## Output and limits

The script saves `phone_numbers.txt` in the folder where you run the command. It reads output from previous versions and updates the counts when you enter a valid number. Exiting without entering a valid number leaves the file untouched. If an existing file cannot be read, the script reports the error and preserves the file.

Phone numbers are stored as plain text. Use fictional numbers in public examples and bug reports. The companion `phone_numbers.lock` file coordinates updates when multiple copies of the script are running in the same folder.

Started from the [PyHub template](https://github.com/SADEGmv/PyHub). Licensed under [MPL-2.0](LICENSE).

## Tests

Run `python -m unittest discover -s tests -v` from the repository folder. The tests use temporary directories and fictional numbers.

## فارسی

ابزار سادهٔ پایتون برای قالب‌بندی شماره‌های ده‌رقمی و شمارش شماره‌های تکراری بین اجراها. شماره‌ها در فایل متنی ذخیره می‌شوند و اگر شمارهٔ معتبری وارد نکنید، فایل قبلی دست‌نخورده می‌ماند.
