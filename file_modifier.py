#!/usr/bin/env python3
"""
file_modifier.py

Reads a text file (asked from the user or provided as an argument),
cleans it, and writes a modified version to a new file.

Modifications:
 - strips trailing whitespace
 - normalizes line endings
 - collapses multiple consecutive blank lines into one
 - optional: add line numbers
 - optional: change case (upper/lower)

Error handling:
 - FileNotFoundError, IsADirectoryError, PermissionError, UnicodeDecodeError
"""

import os
import sys

def generate_output_name(in_path):
    base, ext = os.path.splitext(in_path)
    if ext == '':
        return base + '_modified'
    return base + '_modified' + ext

def process_lines(lines, add_line_numbers=False, case='none'):
    """
    lines: list of strings with newline chars
    add_line_numbers: boolean
    case: 'none', 'upper', or 'lower'
    """
    out = []
    blank_count = 0
    for i, line in enumerate(lines, start=1):
        # remove CR/LF and trailing spaces
        s = line.rstrip('\r\n').rstrip()
        if s == '':
            blank_count += 1
            # keep at most one blank line
            if blank_count > 1:
                continue
            processed = ''
        else:
            blank_count = 0
            if case == 'upper':
                processed = s.upper()
            elif case == 'lower':
                processed = s.lower()
            else:
                processed = s
        if add_line_numbers and processed != '':
            # 4-digit padded line numbers for readability
            processed = f"{i:4d}: {processed}"
        out.append(processed + '\n')
    return out

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Read a file, clean it, and write a modified copy.')
    parser.add_argument('input', nargs='?', help='Input filename (optional). If omitted, you will be prompted.')
    parser.add_argument('-o', '--output', help='Output filename (optional). Default: add _modified before ext.')
    args = parser.parse_args()

    infile = args.input
    if not infile:
        infile = input('Enter input filename: ').strip()
    if not infile:
        print('No filename provided. Exiting.')
        sys.exit(1)

    # Try opening the file with robust error handling
    try:
        with open(infile, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"Error: File not found: {infile}")
        sys.exit(2)
    except IsADirectoryError:
        print(f"Error: The path is a directory, not a file: {infile}")
        sys.exit(3)
    except PermissionError:
        print(f"Error: Permission denied reading file: {infile}")
        sys.exit(4)
    except UnicodeDecodeError:
        # try to read with replacement to salvage content
        try:
            with open(infile, 'r', encoding='utf-8', errors='replace') as f:
                lines = f.readlines()
            print("Warning: file had undecodable bytes; some characters were replaced.")
        except Exception as e:
            print(f"Error: Cannot read file due to encoding issues: {e}")
            sys.exit(5)
    except Exception as e:
        print(f"Unexpected error reading file: {e}")
        sys.exit(6)

    # Ask for options (simple interactive choices)
    resp = input('Add line numbers? (y/N): ').strip().lower()
    add_line_numbers = (resp == 'y')
    resp = input('Convert case? (none / upper / lower) [none]: ').strip().lower()
    if resp not in ('', 'none', 'upper', 'lower'):
        resp = 'none'
    case = resp or 'none'

    output = args.output or generate_output_name(infile)
    if not args.output:
        print(f'No output filename given. Using: {output}')

    # Attempt to write output
    try:
        with open(output, 'w', encoding='utf-8') as f:
            f.writelines(process_lines(lines, add_line_numbers=add_line_numbers, case=case))
    except PermissionError:
        print(f"Error: Permission denied writing file: {output}")
        sys.exit(7)
    except IsADirectoryError:
        print(f"Error: Output path is a directory: {output}")
        sys.exit(8)
    except Exception as e:
        print(f"Unexpected error writing file: {e}")
        sys.exit(9)

    print(f"Success: modified file written to: {output}")

if __name__ == '__main__':
    main()
