
<div align="center">

#  DC-2 — PENETRATION TESTING WALKTHROUGH

### From WordPress Enumeration to Root Access

<img src="https://img.shields.io/badge/PLATFORM-VirtualBox-blue?style=for-the-badge&logo=virtualbox&logoColor=white"/>
<img src="https://img.shields.io/badge/OS-Debian%208-orange?style=for-the-badge&logo=debian&logoColor=white"/>
<img src="https://img.shields.io/badge/CMS-WordPress-21759B?style=for-the-badge&logo=wordpress&logoColor=white"/>
<img src="https://img.shields.io/badge/STATUS-COMPLETED-success?style=for-the-badge"/>

<br/>

**A hands-on journey through reconnaissance, web enumeration, credential discovery, restricted shells, Linux privilege escalation and root access.**

<br/>

[📖 Read the Medium Article](https://medium.com/@sharatsunnithan3/dc-2-walkthrough-from-wordpress-enumeration-to-root-access-b16a44554025)

[💻 GitHub Profile](https://github.com/SHARAT-S-UNNITHAN)

</div>

---

## 🧭 Table of Contents

- [Overview](#-overview)
- [Lab Environment](#-lab-environment)
- [Tools Used](#-tools-used)
- [Attack Chain](#-attack-chain)
- [Reconnaissance](#-1-reconnaissance)
- [Port Scanning](#-2-port-scanning)
- [WordPress Enumeration](#-3-wordpress-enumeration)
- [Custom Wordlist](#-4-custom-wordlist-generation)
- [Initial Access](#-5-initial-access)
- [SSH and Restricted Shell](#-6-ssh-and-restricted-shell)
- [User Pivoting](#-7-user-pivoting)
- [Privilege Escalation](#-8-privilege-escalation)
- [Flag Summary](#-flag-summary)
- [Credentials](#-credential-summary)
- [Security Findings](#-security-findings)
- [Dead Ends](#-dead-ends-and-troubleshooting)
- [Lessons Learned](#-lessons-learned)
- [Evidence Directory](#-evidence-directory)
- [Final Thoughts](#-final-thoughts)

---

## 🔍 Overview

DC-2 is an intentionally vulnerable Linux machine that demonstrates how multiple smaller security weaknesses can be chained together to achieve complete system compromise.

This assessment was performed manually against my own authorized lab VM.

Instead of relying on a single vulnerability, the process involved:

- Network reconnaissance
- Full TCP port scanning
- WordPress enumeration
- Username discovery
- Custom wordlist generation using CeWL
- Credential discovery
- SSH authentication
- Restricted-shell analysis
- Local user pivoting
- Sudo permission enumeration
- Linux privilege escalation

The most interesting part of this machine was how its flags provided clues about the next stage of the assessment.

> Sometimes the biggest challenge isn't finding a vulnerability. It's understanding how different weaknesses connect.

---

## 🖥️ Lab Environment

| Property | Details |
|---|---|
| Target | DC-2 |
| Target IP | `10.0.2.8` |
| Attacker IP | `10.0.2.3` |
| Network Interface | eth0 |
| Operating System | Debian GNU/Linux 8 |
| Kernel | 3.16.0-4-586 |
| Web Server | Apache 2.4.10 |
| CMS | WordPress 4.7.10 |
| SSH | OpenSSH 6.7p1 |
| SSH Port | 7744 |
| Assessment Date | 30 November 2026 |
| Authorization | Owner-confirmed lab VM |

**Scope:** All 65,535 TCP ports and the top 100 UDP ports on the specified target only.

**Constraints:** No denial-of-service, persistence or destructive actions.

---

## 🛠️ Tools Used

| Tool | Version | Purpose |
|---|---|---|
| Nmap | 7.991 | Network scanning |
| WPScan | 4.1.0 | WordPress enumeration |
| CeWL | 6.2.1 | Custom wordlist generation |
| Gobuster | 3.8.2 | Directory enumeration |
| Nikto | 2.6.1 | Web server assessment |
| ffuf | 2.3.0 | Web fuzzing |
| curl | 8.22.0 | HTTP requests |
| Paramiko | 5.0.0 | SSH interaction |
| Python | 3.14.8 | Automation |

---

## 🔗 Attack Chain

The complete progression from initial discovery to root access.

```text
                   ┌──────────────────┐
                   │    DC-2 TARGET   │
                   │    10.0.2.8      │
                   └────────┬─────────┘
                            │
                            ▼
                   ┌──────────────────┐
                   │  RECONNAISSANCE  │
                   │    Nmap Scan     │
                   └────────┬─────────┘
                            │
                            ▼
                   ┌──────────────────┐
                   │   PORT 80 / 7744 │
                   │ HTTP / SSH       │
                   └────────┬─────────┘
                            │
                            ▼
                   ┌──────────────────┐
                   │ WORDPRESS ENUM   │
                   │ WPScan          │
                   └────────┬─────────┘
                            │
                            ▼
                   ┌──────────────────┐
                   │   FLAG 1         │
                   │   CeWL Hint      │
                   └────────┬─────────┘
                            │
                            ▼
                   ┌──────────────────┐
                   │ CUSTOM WORDLIST  │
                   │ 238 Candidates   │
                   └────────┬─────────┘
                            │
                            ▼
                   ┌──────────────────┐
                   │ INITIAL ACCESS   │
                   │ Jerry / Tom      │
                   └────────┬─────────┘
                            │
                            ▼
                   ┌──────────────────┐
                   │ SSH AS TOM       │
                   │ Restricted Bash │
                   └────────┬─────────┘
                            │
                            ▼
                   ┌──────────────────┐
                   │ USER PIVOT       │
                   │ Tom → Jerry      │
                   └────────┬─────────┘
                            │
                            ▼
                   ┌──────────────────┐
                   │ SUDO ENUMERATION │
                   │ NOPASSWD: Git    │
                   └────────┬─────────┘
                            │
                            ▼
                   ┌──────────────────┐
                   │ ROOT ACCESS      │
                   │ Final Flag       │
                   └──────────────────┘
```

---

## 🔎 1. Reconnaissance

The first step was checking whether the target was reachable.

```bash
ping -c 3 -W 2 10.0.2.8
```

The machine responded successfully with no packet loss.

Next, I checked the ARP entry:

```bash
ip neigh show 10.0.2.8
```

The MAC address started with `08:00:27`, associated with Oracle VirtualBox virtual network interfaces.

This provided an initial indication that the target was a virtual machine.

---

## 🌐 2. Port Scanning

### Quick scan

```bash
nmap -Pn -T4 --top-ports 1000 --open 10.0.2.8
```

Only port 80 was identified.

### Full TCP scan

```bash
nmap -Pn -p- -T4 --open --min-rate 1500 10.0.2.8
```

Two open ports were discovered:

| Port | Service |
|---|---|
| 80/tcp | HTTP |
| 7744/tcp | SSH |

### Service detection

```bash
nmap -Pn -sV -sC -p80,7744 10.0.2.8
```

Identified services:

- Apache HTTP Server 2.4.10
- OpenSSH 6.7p1

### UDP scan

The top 100 UDP ports were also scanned.

Results:

- 85 open|filtered
- 15 closed
- No confirmed open UDP service

UDP results were treated as inconclusive.

---

## 🌍 3. WordPress Enumeration

The web server redirected requests to:

```text
http://dc-2/
```

The hostname was not resolving from the attacking machine.

Instead of changing the system-wide hosts file, I used:

```bash
curl --resolve dc-2:80:10.0.2.8 http://dc-2/
```

The website loaded successfully.

Technology discovered:

- WordPress 4.7.10
- Twenty Seventeen theme
- Apache 2.4.10

### WPScan enumeration

```bash
wpscan --url http://dc-2/ --enumerate u --no-banner
```

Discovered users:

```text
admin
jerry
tom
```

The public website also contained a page called Flag.

### Flag 1

The page provided a clue:

> Your usual wordlists probably won't work, so instead, maybe you just need to be cewl.

This pointed toward CeWL.

---

## 📚 4. Custom Wordlist Generation

CeWL was used to extract words from the website.

```bash
cewl -d 2 -m 3 -w evidence/cewl_raw.txt http://dc-2/
```

Generated wordlist:

**238 entries**

During the authorized lab assessment, WPScan identified the following credentials:

| Username | Password |
|---|---|
| jerry | adipiscing |
| tom | parturient |

The important observation was that the passwords were ordinary words present in the website's own content.

---

## 🔐 5. Initial Access

I authenticated to WordPress using Jerry's recovered credentials.

The initial curl-based session handling produced repeated redirects to the login page.

I switched to Python requests with an explicit Host header, which successfully maintained the authenticated session.

After accessing the WordPress administration area, I discovered another page:

### Flag 2

Page ID: `21`

The page suggested finding another entry point rather than exploiting WordPress directly.

This led me back to the SSH service.

---

## 🐧 6. SSH and Restricted Shell

SSH was running on port 7744.

Tom's recovered credentials provided access.

However, the login shell was:

```text
/bin/rbash
```

Tom had a restricted PATH:

```text
/home/tom/usr/bin
```

Available binaries:

- less
- ls
- scp
- vi

### Flag 3

Located at:

```text
/home/tom/flag3.txt
```

The file was readable using `less`.

The message suggested switching from Tom to Jerry.

### Restricted-shell discovery

The available `vi` binary provided an escape route from the intentionally restricted environment.

After obtaining a regular Bash shell, I restored the standard PATH:

```bash
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
```

The user identity was verified:

```bash
id
```

The shell was now unrestricted, but the account was still Tom.

---

## 🔄 7. User Pivoting

The clue from Flag 3 pointed toward `su`.

I switched to Jerry:

```bash
su jerry
```

Jerry's system password was the same as the WordPress password discovered earlier.

This demonstrated the impact of password reuse.

An interesting detail emerged during investigation.

Direct SSH login as Jerry failed, despite the correct password.

Inspection of SSH configuration revealed:

```text
AllowUsers tom
```

Only Tom was permitted to authenticate through SSH.

This was an authorization restriction rather than an incorrect password.

### Flag 4

Located at:

```text
/home/jerry/flag4.txt
```

The file contained the final-stage hint.

---

## 👑 8. Privilege Escalation

As Jerry, I inspected sudo permissions:

```bash
sudo -l
```

The result showed:

```text
User jerry may run the following commands:

(root) NOPASSWD: /usr/bin/git
```

Git version:

```text
git version 2.1.4
```

This was the critical privilege-escalation finding.

The passwordless sudo permission allowed Git to execute with root privileges.

Git's help pager provided a shell escape in this lab.

Root access was obtained and verified:

```text
uid=0(root) gid=0(root) groups=0(root)
```

### Final Flag

Location:

```text
/root/final-flag.txt
```

The final file contained the congratulatory message confirming completion.

<details>
<summary><strong>🏆 Flag Summary — Expand to view</strong></summary>

| Flag | Source | Access |
|---|---|---|
| Flag 1 | WordPress public page | Unauthenticated |
| Flag 2 | WordPress page ID 21 | Jerry |
| Flag 3 | `/home/tom/flag3.txt` | Tom |
| Flag 4 | `/home/jerry/flag4.txt` | Local user |
| Final | `/root/final-flag.txt` | Root |

</details>

---

## 🔑 Credential Summary

| Service | Username | Password |
|---|---|---|
| WordPress | jerry | adipiscing |
| WordPress | tom | parturient |
| SSH | tom | parturient |
| Local `su` | jerry | adipiscing |

These credentials are included as historical evidence from the intentionally vulnerable lab VM, not as real-world account credentials.

---

## ⚠️ Security Findings

| Finding | Security Impact |
|---|---|
| Username enumeration | Exposed valid account names |
| Weak passwords | Enabled credential discovery |
| No effective login rate limiting | Allowed repeated login attempts |
| Password reuse | Enabled local account pivoting |
| Restricted-shell weaknesses | Allowed shell escape |
| Passwordless sudo for Git | Enabled root privilege escalation |
| Outdated software | Increased overall security exposure |
| Missing security headers | Reduced browser-side protection |

### Important observations

The outdated Apache, WordPress and SSH versions were identified but were not exploited in this attack chain.

WPScan plugin/theme vulnerability matching remained unverified because an API token was unavailable.

---

## 🧩 Dead Ends and Troubleshooting

| Problem | What I discovered |
|---|---|
| `/wp-json/` returned 404 | REST API was available under `/index.php/wp-json/` |
| Hostname did not resolve | Used `curl --resolve` |
| WordPress login loop | Switched to Python requests |
| Jerry SSH authentication failed | `AllowUsers tom` restricted SSH access |
| Restricted shell blocked commands | Investigated available binaries |
| WPScan vulnerability enumeration aborted | API token required |

These issues helped distinguish tool-related problems from actual target-side restrictions.

---

## 🧠 Lessons Learned

DC-2 reinforced several important security principles:

1. Enumeration is essential before attempting exploitation.
2. Website content can unintentionally expose useful password candidates.
3. Username enumeration makes authentication attacks more targeted.
4. Password reuse can connect separate security boundaries.
5. Restricted shells must be configured carefully.
6. General-purpose binaries should not receive unrestricted root permissions.
7. Sudo permissions deserve careful auditing.
8. Every finding should be verified rather than assumed.

---

## 📁 Evidence Directory

All original assessment evidence was maintained under:

```text
/home/shrdx/Documents/DC-2/
```

Important files included:

```text
DC-2/
├── evidence/
├── session_log.txt
├── ports_quick.txt
├── ports_full.txt
├── udp_top100.txt
├── services.txt
├── nikto.txt
├── wpscan_users.txt
├── wpscan_bruteforce.txt
├── cewl_raw.txt
├── web_flag_page.html
├── wp_admin_jerry.html
├── flag2_extract.log
├── ssh_tom_flag3_less.log
├── ssh_escape_su.log
├── ssh_privesc_git_final.log
├── root_enum.log
└── flags_extracted.txt
```

The original logs contain the detailed command outputs and supporting evidence.

---

## 📖 Read the Full Medium Walkthrough

<div align="center">

### Want the complete walkthrough?

The full narrative, including the investigation process, technical observations, command explanations and troubleshooting, is published on Medium.

<br/>

[![Read on Medium](https://img.shields.io/badge/READ%20FULL%20ARTICLE-000000?style=for-the-badge&logo=medium&logoColor=white)](https://medium.com/@sharatsunnithan3/dc-2-walkthrough-from-wordpress-enumeration-to-root-access-b16a44554025)

**[DC-2 Walkthrough: From WordPress Enumeration to Root Access](https://medium.com/@sharatsunnithan3/dc-2-walkthrough-from-wordpress-enumeration-to-root-access-b16a44554025)**

</div>

---

## 🎯 Final Thoughts

DC-2 was a valuable practical exercise in understanding how individual security weaknesses can be chained into a complete compromise.

The successful path involved:

**Reconnaissance → Enumeration → Credential Discovery → Initial Access → SSH → User Pivoting → Sudo Enumeration → Root Access**

The biggest takeaway:

> A system does not need one critical vulnerability to become compromised. Multiple smaller weaknesses can be enough when they are chained together.

---

<div align="center">

### AUTHOR

**SHARAT S UNNITHAN**

[![GitHub](https://img.shields.io/badge/GitHub-SHARAT--S--UNNITHAN-181717?style=for-the-badge&logo=github)](https://github.com/SHARAT-S-UNNITHAN)

[![Medium](https://img.shields.io/badge/Medium-Read%20My%20Articles-000000?style=for-the-badge&logo=medium)](https://medium.com/@sharatsunnithan3)

<br/>

**DC-2 — LAB COMPLETED**

<sub>Documented for educational and authorized security testing purposes only.</sub>

</div>

---

<sub>Disclaimer: This walkthrough documents an owner-authorized assessment of an intentionally vulnerable lab VM. All techniques were performed within the specified scope. No denial-of-service activity, persistence mechanisms or destructive actions were performed.</sub>
