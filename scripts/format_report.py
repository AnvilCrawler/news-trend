#!/usr/bin/env python3
import sys, json

def main():
    data = json.load(sys.stdin)
    lines = ["# Daily News Summary", ""]
    for area, stories in data.items():
        lines.append(f"## {area}")
        for s in stories:
            title = s.get('title', 'No title')
            url = s.get('url', '#')
            source = s.get('source', 'Unknown')
            pubdate = s.get('pubdate', '')
            lines.append(f"- [{title}]({url}) ({source}) - {pubdate}")
        lines.append("")
    sys.stdout.write("\n".join(lines))

if __name__ == "__main__":
    main()
