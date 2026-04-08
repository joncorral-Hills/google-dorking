#!/usr/bin/env python3
"""
dork_builder.py — Generates Google dork queries from a target + goal.
Usage:
    python3 dork_builder.py --target "example.com" --goal "exposed env files"
    python3 dork_builder.py --target "Acme Corp" --goal "email addresses" --url
    python3 dork_builder.py --list-goals
"""

import argparse
import urllib.parse
from typing import Optional

# --- Dork Template Library ---
# Each goal maps to a list of (description, template) tuples.
# Use {target} as placeholder for the domain or name.

DORK_TEMPLATES: dict[str, list[tuple[str, str]]] = {
    "exposed env files": [
        ("Env files with DB credentials",   'site:{target} ext:env "DB_PASSWORD"'),
        ("Env files with secret keys",       'site:{target} ext:env "SECRET_KEY"'),
        ("AWS secrets in env files",         'site:{target} ext:env "AWS_SECRET_ACCESS_KEY"'),
        ("Generic .env exposure",            'site:{target} ".env" "APP_KEY="'),
    ],
    "open directories": [
        ("Open index directories",           'intitle:"index of" site:{target}'),
        ("Parent directory listings",        'intitle:"index of" "parent directory" site:{target}'),
        ("Directory listing pages",          'intitle:"directory listing" site:{target}'),
    ],
    "exposed credentials": [
        ("Passwords in XML",                 'site:{target} filetype:xml intext:"password"'),
        ("Passwords in config files",        'site:{target} ext:cfg intext:"password ="'),
        ("Passwords in SQL dumps",           'site:{target} filetype:sql intext:"password"'),
        ("Private SSH/RSA keys",             'site:{target} intext:"-----BEGIN RSA PRIVATE KEY-----"'),
        ("OpenSSH private keys",             'site:{target} intext:"-----BEGIN OPENSSH PRIVATE KEY-----"'),
    ],
    "email addresses": [
        ("Emails on-site",                   'site:{target} intext:"@{target}"'),
        ("Emails referencing domain off-site", '"@{target}" -site:{target}'),
        ("CSV files with email column",      'site:{target} filetype:csv intext:"email"'),
        ("XLS files with email addresses",   'site:{target} filetype:xls intext:"email" "@"'),
    ],
    "ip addresses": [
        ("Server status pages",              'site:{target} intitle:"Apache" "server status"'),
        ("Nginx server info",                'site:{target} intitle:"nginx"'),
        ("Tomcat on port 8080",              'inurl:":8080" site:{target}'),
        ("Elasticsearch exposure",           'inurl:":9200" site:{target} intitle:"elasticsearch"'),
    ],
    "subdomains": [
        ("All indexed subdomains",           'site:*.{target}'),
        ("Subdomains excluding www",         'site:*.{target} -www'),
        ("Dev/staging environments",         'site:dev.{target} OR site:staging.{target} OR site:test.{target}'),
        ("API subdomains",                   'site:api.{target}'),
    ],
    "login portals": [
        ("Generic login pages",              'site:{target} inurl:login'),
        ("Admin panels",                     'site:{target} inurl:admin'),
        ("WordPress login",                  'site:{target} inurl:"/wp-login.php"'),
        ("cPanel access",                    'site:{target} inurl:cpanel'),
        ("Grafana / monitoring",             'site:{target} intitle:"Grafana"'),
        ("Jenkins CI",                       'site:{target} intitle:"Jenkins"'),
    ],
    "api keys": [
        ("API keys on-site",                 'site:{target} intext:"api_key"'),
        ("API secrets on-site",              'site:{target} intext:"api_secret"'),
        ("Auth tokens on-site",              'site:{target} intext:"access_token"'),
        ("GitHub leaks for target",          'site:github.com "{target}" "api_key"'),
        ("Pastebin leaks for target",        'site:pastebin.com "{target}" "api_key"'),
    ],
    "database exposure": [
        ("SQL dump files",                   'site:{target} filetype:sql "INSERT INTO"'),
        ("phpMyAdmin interface",             'intitle:"phpMyAdmin" inurl:phpmyadmin site:{target}'),
        ("MongoDB exposure",                 'inurl:":27017" intitle:"mongo" site:{target}'),
        ("Elasticsearch index",              'inurl:":9200/_cat" site:{target}'),
    ],
    "cloud storage": [
        ("AWS S3 buckets",                   'site:s3.amazonaws.com "{target}"'),
        ("Google Cloud Storage",             'site:storage.googleapis.com "{target}"'),
        ("Azure Blob Storage",               'site:blob.core.windows.net "{target}"'),
    ],
    "file exposure": [
        ("PDF documents",                    'site:{target} filetype:pdf'),
        ("Word documents",                   'site:{target} filetype:docx OR filetype:doc'),
        ("Excel spreadsheets",               'site:{target} filetype:xlsx OR filetype:xls'),
        ("Backup archives",                  'site:{target} ext:bak OR ext:old OR ext:backup'),
        ("Log files",                        'site:{target} ext:log'),
    ],
    "cameras": [
        ("webcamXP feeds",                   'intitle:"webcamXP" inurl:8080'),
        ("AXIS camera feeds",                'intitle:"Live View / - AXIS"'),
        ("Generic IP camera index",          'inurl:"/view/index.shtml"'),
        ("Network Camera",                   'intitle:"Network Camera NetworkCamera"'),
    ],
    "error pages": [
        ("Stack trace exposure",             'site:{target} "stack trace"'),
        ("MySQL errors",                     'site:{target} intext:"SQL syntax" intext:"mysql_fetch"'),
        ("PHP warnings",                     'site:{target} intext:"Warning: mysql_connect"'),
        ("Python tracebacks",                'site:{target} intext:"Traceback (most recent call"'),
    ],
    "person research": [
        ("LinkedIn profile",                 'site:linkedin.com "{target}"'),
        ("Email addresses for person",       '"{target}" "@gmail.com" OR "@yahoo.com" OR "@outlook.com"'),
        ("Phone numbers for person",         '"{target}" intext:"phone" OR intext:"mobile"'),
        ("Social media profiles",            '"{target}" site:twitter.com OR site:facebook.com OR site:instagram.com'),
    ],
}

GOAL_ALIASES: dict[str, str] = {
    "env":        "exposed env files",
    "dirs":       "open directories",
    "creds":      "exposed credentials",
    "emails":     "email addresses",
    "ips":        "ip addresses",
    "subs":       "subdomains",
    "login":      "login portals",
    "portals":    "login portals",
    "apis":       "api keys",
    "db":         "database exposure",
    "cloud":      "cloud storage",
    "files":      "file exposure",
    "cam":        "cameras",
    "cameras":    "cameras",
    "errors":     "error pages",
    "person":     "person research",
}


def resolve_goal(goal: str) -> Optional[str]:
    g = goal.lower().strip()
    if g in DORK_TEMPLATES:
        return g
    if g in GOAL_ALIASES:
        return GOAL_ALIASES[g]
    # Fuzzy: check if any template key contains the goal as a substring
    for key in DORK_TEMPLATES:
        if g in key:
            return key
    return None


def build_url(dork: str) -> str:
    return f"https://www.google.com/search?q={urllib.parse.quote(dork)}"


def main():
    parser = argparse.ArgumentParser(
        description="Build Google dork queries from a target and goal."
    )
    parser.add_argument("--target", "-t", help="Domain or name to dork (e.g. example.com)")
    parser.add_argument("--goal", "-g", help="What to find (e.g. 'exposed env files', 'email addresses')")
    parser.add_argument("--url", "-u", action="store_true", help="Output as Google search URLs")
    parser.add_argument("--list-goals", action="store_true", help="List all supported goals")
    args = parser.parse_args()

    if args.list_goals:
        print("\n📋 Supported Goals:\n")
        for goal in sorted(DORK_TEMPLATES.keys()):
            aliases = [k for k, v in GOAL_ALIASES.items() if v == goal]
            alias_str = f"  (aliases: {', '.join(aliases)})" if aliases else ""
            print(f"  • {goal}{alias_str}")
        print()
        return

    if not args.target or not args.goal:
        parser.print_help()
        return

    resolved = resolve_goal(args.goal)
    if not resolved:
        print(f"\n❌ Unknown goal: '{args.goal}'")
        print("   Use --list-goals to see available goals.\n")
        return

    templates = DORK_TEMPLATES[resolved]
    target = args.target.strip()
    # Strip protocol if provided
    if "://" in target:
        target = target.split("://", 1)[1].rstrip("/")

    print(f"\n🔍 Google Dorks — Target: {target} | Goal: {resolved}\n")
    print("─" * 60)

    for i, (desc, template) in enumerate(templates, 1):
        dork = template.replace("{target}", target)
        print(f"\n[{i}] {desc}")
        if args.url:
            print(f"    URL: {build_url(dork)}")
        else:
            print(f"    {dork}")

    print("\n─" * 60)
    print(f"  {len(templates)} dorks generated.\n")
    if not args.url:
        print("  Tip: Add --url to get clickable Google search links.\n")


if __name__ == "__main__":
    main()
