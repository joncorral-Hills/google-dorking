# Google Dorking Operator Reference

## Table of Contents

1. [Core Operators](#1-core-operators)
2. [File & Directory Discovery](#2-file--directory-discovery)
3. [Credential & Secret Exposure](#3-credential--secret-exposure)
4. [Email & Contact Harvesting](#4-email--contact-harvesting)
5. [IP, Server & Infrastructure](#5-ip-server--infrastructure)
6. [Login & Admin Portals](#6-login--admin-portals)
7. [Subdomain Enumeration](#7-subdomain-enumeration)
8. [IoT / Camera Discovery](#8-iot--camera-discovery)
9. [Code Repository Leaks](#9-code-repository-leaks)
10. [Database Exposure](#10-database-exposure)
11. [Cloud Storage Exposure](#11-cloud-storage-exposure)
12. [Social Engineering & Profile Research](#12-social-engineering--profile-research)
13. [Operator Combinations Cheatsheet](#13-operator-combinations-cheatsheet)

---

## 1. Core Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `site:` | Restrict results to a domain or subdomain | `site:target.com` |
| `inurl:` | Match text in the URL | `inurl:admin/login` |
| `intitle:` | Match text in the page title | `intitle:"index of"` |
| `intext:` | Match text in the page body | `intext:"password"` |
| `filetype:` | Filter by file extension | `filetype:pdf` |
| `ext:` | Alias for filetype | `ext:env` |
| `cache:` | View Google's cached version | `cache:target.com` |
| `link:` | Pages that link to a URL (deprecated in Google) | `link:target.com` |
| `related:` | Find similar websites | `related:target.com` |
| `info:` | Summary of a URL | `info:target.com` |
| `allintitle:` | All words must appear in title | `allintitle: index of private` |
| `allinurl:` | All words must appear in URL | `allinurl: admin login panel` |
| `allintext:` | All words must appear in body | `allintext: username password` |
| `before:` | Results before a date | `before:2024-01-01` |
| `after:` | Results after a date | `after:2023-01-01` |
| `AROUND(n)` | Words within n words of each other | `"admin" AROUND(3) "password"` |
| `-` | Exclude a term | `-site:support.target.com` |
| `*` | Wildcard | `"api_*_key"` |
| `"..."` | Exact phrase | `"BEGIN RSA PRIVATE KEY"` |
| `OR` / `\|` | Boolean OR | `filetype:env OR filetype:cfg` |
| `..` | Number range | `port:8080..9090` |

---

## 2. File & Directory Discovery

### Open Directories
```
intitle:"index of" site:target.com
intitle:"index of" "parent directory" site:target.com
intitle:"index of" site:target.com -html -htm -php -asp
intitle:"directory listing" site:target.com
```

### Configuration & Environment Files
```
site:target.com ext:env
site:target.com ext:cfg
site:target.com ext:conf
site:target.com ext:ini intext:"database"
site:target.com filetype:xml intext:"config"
site:target.com ".env" intext:"DB_PASSWORD"
```

### Log Files
```
site:target.com ext:log
site:target.com filetype:log intext:"error"
site:target.com intitle:"log file" inurl:log
```

### Backup Files
```
site:target.com ext:bak
site:target.com ext:old
site:target.com ext:backup
site:target.com inurl:backup filetype:zip
site:target.com "site.tar.gz" OR "backup.zip"
```

### Office & Data Files
```
site:target.com filetype:doc OR filetype:docx
site:target.com filetype:xls OR filetype:xlsx
site:target.com filetype:pdf "confidential"
site:target.com filetype:csv intext:"email"
site:target.com filetype:pptx "internal"
```

---

## 3. Credential & Secret Exposure

### Environment Variables
```
site:target.com ext:env "SECRET_KEY"
site:target.com ext:env "DB_PASSWORD"
site:target.com ext:env "AWS_SECRET_ACCESS_KEY"
site:target.com ".env" "APP_KEY="
```

### Private Keys
```
intext:"-----BEGIN RSA PRIVATE KEY-----"
intext:"-----BEGIN PGP PRIVATE KEY BLOCK-----"
intext:"-----BEGIN OPENSSH PRIVATE KEY-----" site:target.com
```

### Passwords in Files
```
site:target.com filetype:xml intext:"password"
site:target.com filetype:json intext:"password"
site:target.com filetype:txt intext:"password"
site:target.com filetype:sql intext:"password"
intext:"password =" site:target.com ext:cfg
```

### API Keys & Tokens
```
site:target.com intext:"api_key"
site:target.com intext:"api_secret"
site:target.com intext:"access_token"
site:target.com intext:"auth_token"
site:target.com intext:"client_secret"
site:github.com "target.com" "api_key"
site:pastebin.com "target.com" "password"
```

---

## 4. Email & Contact Harvesting

### Direct Email Discovery
```
site:target.com intext:"@target.com"
"@target.com" -site:target.com
site:target.com filetype:csv intext:"email"
site:target.com filetype:xls intext:"email" "@"
site:target.com intext:"contact us" intext:"@"
```

### LinkedIn / Social Profiles
```
site:linkedin.com "target.com" "email"
site:linkedin.com/in "target company name"
site:twitter.com "@" "target.com"
```

### WHOIS / Registration Data
```
"target.com" intext:"registrant email"
"target company" site:whois.domaintools.com
```

### Mail Server Config Leaks
```
site:target.com filetype:txt intext:"mail"
site:target.com ext:conf "smtp"
site:target.com inurl:config intext:"sendgrid"
```

---

## 5. IP, Server & Infrastructure

### Server Headers & Tech Stack
```
site:target.com intitle:"Apache" "server status"
site:target.com intitle:"nginx"
site:target.com intext:"powered by" inurl:target
intitle:"phpMyAdmin" site:target.com
```

### Open Ports & Services
```
intitle:"Tomcat" inurl:8080 site:target.com
inurl:":8443" site:target.com
inurl:":3000" site:target.com
inurl:":9200" site:target.com intitle:"elasticsearch"
```

### Error Pages (Stack Traces)
```
site:target.com "stack trace" OR "fatal error" OR "exception"
site:target.com intext:"SQL syntax" intext:"mysql_fetch"
site:target.com intext:"Warning: mysql_connect"
site:target.com intext:"Notice: Undefined variable"
```

### Version Information
```
site:target.com intext:"version" ext:txt
site:target.com intitle:"readme" ext:md OR ext:txt
site:target.com "x-powered-by" filetype:html
```

---

## 6. Login & Admin Portals

### Generic Login Pages
```
site:target.com inurl:login
site:target.com inurl:admin
site:target.com inurl:signin
site:target.com inurl:portal
site:target.com intitle:"Login" OR intitle:"Sign In"
site:target.com inurl:admin/index
site:target.com inurl:wp-admin
site:target.com inurl:cpanel
```

### Specific Admin Systems
```
site:target.com intitle:"Joomla!" inurl:administrator
site:target.com inurl:"/admin/login.php"
site:target.com inurl:"/wp-login.php"
site:target.com inurl:"/user/login"
site:target.com intitle:"Grafana"
site:target.com intitle:"Kibana"
site:target.com intitle:"Jenkins"
```

### Default Credentials Pages
```
intitle:"RouterOS" AND inurl:"webfig"
intitle:"D-Link" inurl:"/html/index.html"
intitle:"DD-WRT" intext:"default password"
```

---

## 7. Subdomain Enumeration

### Google Subdomain Discovery
```
site:*.target.com
site:*.target.com -www
site:*.target.com -www -mail -smtp
```

### Certificate Transparency (via web)
```
site:crt.sh "%.target.com"
```

### Subdomain Specific Apps
```
site:dev.target.com
site:staging.target.com
site:test.target.com
site:api.target.com
site:mail.target.com
site:vpn.target.com
```

### DNS & Zone Transfers (OSINT)
```
"target.com" site:dnsdumpster.com
"target.com" site:securitytrails.com
```

---

## 8. IoT / Camera Discovery

### IP Cameras
```
intitle:"webcamXP" inurl:8080
intitle:"Live View / - AXIS"
inurl:"/view/index.shtml"
intitle:"Network Camera NetworkCamera"
inurl:CgiStart?page=Single
intitle:"MOBOTIX M1" intext:"Open Menu"
intitle:"EvoCam" inurl:"webcam.html"
intitle:"Toshiba Network Camera" user login
intitle:"surveillance" OR intitle:"camera" inurl:Viewer
```

### Printers & Networked Devices
```
intitle:"HP Jetdirect" "To configure"
intitle:"Xerox" inurl:status
intext:"RICOH" intitle:"web image monitor"
intitle:"EPSON" inurl:"/cgi-bin/"
```

### SCADA / Industrial Systems
```
intitle:"SCADA Login" inurl:login
inurl:"FactoryTalk" intitle:login
intitle:"Siemens" inurl:Simatic
```

---

## 9. Code Repository Leaks

### GitHub
```
site:github.com "target.com" ext:env
site:github.com "target.com" "password"
site:github.com "target.com" "PRIVATE KEY"
site:github.com "target.com" "api_key" OR "api_secret"
site:github.com "target.com" filename:.env
```

### Pastebin & Similar
```
site:pastebin.com "target.com" "password"
site:paste2.org "target.com" "password"
site:hastebin.com "target.com"
```

---

## 10. Database Exposure

### SQL Dumps & Backup Files
```
site:target.com filetype:sql
site:target.com filetype:sql intext:"INSERT INTO"
site:target.com filetype:sql intext:"CREATE TABLE"
site:target.com inurl:db_backup ext:sql OR ext:sql.gz
```

### Exposed DB Admin Interfaces
```
intitle:"phpMyAdmin" inurl:phpmyadmin site:target.com
intitle:"Adminer" site:target.com
intitle:"pgAdmin" site:target.com
intitle:"MongoDB" inurl:28017 site:target.com
inurl:":9200/_cat" site:target.com
```

### NoSQL & Other DB Exposure
```
inurl:":27017" intitle:"mongo"
inurl:":6379" intitle:"redis"
inurl:":9200" intitle:"elasticsearch"
```

---

## 11. Cloud Storage Exposure

### AWS S3 Buckets
```
site:s3.amazonaws.com "target"
site:s3.amazonaws.com "target.com"
inurl:".s3.amazonaws.com" "target"
intitle:"index of" site:s3.amazonaws.com
```

### Google Cloud Storage
```
site:storage.googleapis.com "target"
inurl:"storage.googleapis.com" "target.com"
```

### Azure Blob Storage
```
site:blob.core.windows.net "target"
inurl:".blob.core.windows.net" "target"
```

---

## 12. Social Engineering & Profile Research

### Person Lookup
```
"First Last" site:linkedin.com
"First Last" "@gmail.com" OR "@yahoo.com"
"First Last" "target.com" intext:"email"
"First Last" site:facebook.com
"First Last" intext:"phone" OR intext:"mobile"
```

### Company Intel
```
site:target.com "org chart" OR "team" filetype:pdf
site:target.com "employee" OR "staff" filetype:xls
"target company" intext:"internal only"
"target company" filetype:pptx "strategy" OR "roadmap"
```

### Job Postings (Tech Stack Intel)
```
site:linkedin.com "target company" "software engineer"
site:indeed.com "target company"
"target company" site:glassdoor.com
"target company" site:jobs.lever.co
```

---

## 13. Operator Combinations Cheatsheet

### High-Value Combinations

| Goal | Dork |
|------|------|
| Exposed env files | `site:target.com ext:env "DB_"` |
| Open directories | `intitle:"index of" site:target.com` |
| Private keys | `site:target.com "BEGIN RSA PRIVATE KEY"` |
| Login portals | `site:target.com inurl:login OR inurl:admin` |
| SQL dumps | `site:target.com filetype:sql "password"` |
| Camera feeds | `intitle:"webcamXP" inurl:8080` |
| Email harvest | `"@target.com" -site:target.com` |
| S3 leaks | `site:s3.amazonaws.com "target.com"` |
| GitHub leaks | `site:github.com "target.com" "api_key"` |
| Subdomains | `site:*.target.com -www` |
| Error pages | `site:target.com "stack trace"` |
| Pastebin leaks | `site:pastebin.com "target.com" password` |

### Boolean Negation Tricks

Remove noise with `-`:
```
site:target.com -inurl:blog -inurl:news -inurl:article
site:*.target.com -www -mail -smtp -ftp
intitle:"index of" site:target.com -html -htm
```

### Date Filtering for Fresh Data
```
site:target.com after:2024-01-01 filetype:pdf "confidential"
site:github.com "target.com" "password" after:2024-01-01
```
