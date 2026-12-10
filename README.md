<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner-light.svg" width="100%" alt="Kanishka Nambiar banner: a build pipeline and an agent lane meeting an admission gate">
</picture>

<br>

<div align="center">

<b>Hey, I'm Kan.</b> 9 years in DevSecOps and supply chain security

<i>"If a control can't block a deploy or fail a pipeline, it isn't a control yet."</i>

<a href="https://x.com/Kantalkstech">X / Twitter</a> | <a href="https://www.linkedin.com/in/kanishka-nambiar/">LinkedIn</a>

<sub>Open to Lead and Staff roles in platform, AppSec or supply chain security (remote, or hybrid for the right team)</sub>

</div>

---

#### Now: Vikird

<sub>Platform, backend and security lead on a client's early-stage product, on contract.</sub>

- **Supply chain:** GCP in Terraform on zero-CVE Wolfi images. Images are KMS-signed and SLSA-attested, Binary Authorization blocks anything unsigned at admission, and deploys go by digest.
- **AppSec:** there was no program, so I built one: an audit against OWASP's web, LLM and agentic Top 10s, then Semgrep, osv-scanner, Grype and ZAP in CI feeding DefectDojo with fix SLAs. Cleared every open dependency advisory (a few under documented, time-limited exceptions) and every critical/high image CVE.
- An MCP ops server (34 tools) that agents use to triage incidents. It reads only from read-only sources and can only write through the app's real service methods. Every write shows a blast-radius preview and needs a second person's approval, and if it can't be logged, it doesn't run. The team's review and release process runs as 8 multi-agent workflows, including an OWASP-mapped security review.
- **In-app LLM assistant:** its tools call the app's own API, so it can never do more than the user it's acting for. Answers without tool evidence become "don't know", and quality is gated by a 100-case eval set plus shadow scoring of live replies.
- On the backend: NestJS/TypeScript with layered authorization (OIDC at the gateway, RBAC across 4 role tiers, per-tenant checks), chat encrypted at rest with key rotation, and video behind short-lived signed CDN URLs (11x faster median start on 3G).

#### Building

<sub>Lately: how to let AI agents touch real systems without it ending in disaster.</sub>

<table>
<tr>
<td width="33%" valign="top">

**[Sluice](https://github.com/Pyronewbic/Sluice)**<br><sub>`Shell` `containers` `egress firewall`</sub>

Run any project or coding agent in a non-root container behind a default-deny egress firewall, with a receipt of what it reached and what was blocked.

</td>
<td width="33%" valign="top">

**[deskpuck](https://github.com/Pyronewbic/deskpuck)**<br><sub>`Rust` `Swift` `BLE` `macOS / Windows / Linux`</sub>

A Switch 2 Joy-Con (R) as a mouse and keyboard. No drivers, runs as your user. Releases carry build attestations, minisign-signed checksums and signed tags, and the self-updater installs nothing without the embedded key's signature.

</td>
<td width="33%" valign="top">

**[casecomp](https://github.com/Pyronewbic/casecomp)**<br><sub>`Node` `Cloud Run` `Sigstore`</sub>

Pokemon TCG research API on Cloud Run, from an apko base image. Every PR gets an SBOM, Grype and CodeQL, and the cosign-signed images have to clear Binary Authorization.

</td>
</tr>
</table>


#### Upstream: supply chain security

<sub>Public PRs from my Chainguard contract; most of that work went into private repos.</sub>

| Project | Merged work |
| --- | --- |
| wolfi-dev/os | New packages: [node-feature-discovery](https://github.com/wolfi-dev/os/pull/16702), [neuvector-controller](https://github.com/wolfi-dev/os/pull/17841), [opa](https://github.com/wolfi-dev/os/pull/18358), [grafana-rollout-operator](https://github.com/wolfi-dev/os/pull/18726), [kube-metrics-adapter](https://github.com/wolfi-dev/os/pull/25097) |
| wolfi-dev/os | gitlab-runner 17.x: [compat + transforms](https://github.com/wolfi-dev/os/pull/23323), [runner helper entrypoint](https://github.com/wolfi-dev/os/pull/25103) |
| chainguard-images/images | Images: [node-feature-discovery](https://github.com/chainguard-images/images/pull/2502), [grafana-rollout-operator with tests](https://github.com/chainguard-images/images/pull/2648) |
| endoflife.date | [node-feature-discovery](https://github.com/endoflife-date/endoflife.date/pull/4975) lifecycle page |

<details>
<summary>All merged upstream PRs (auto-updated)</summary>

<!-- UPSTREAM:START -->
- [adriadam10/mkw-recomp#1200](https://github.com/adriadam10/mkw-recomp/pull/1200) fix: leave a dump's dot-files (macOS ._ files) out of the setup and the RomFS index (#1199) (2026-12)
- [ZeldaWWHDRecomp/ZeldaWWHDRecomp#918](https://github.com/ZeldaWWHDRecomp/ZeldaWWHDRecomp/pull/918) Decomp build (Linux): an in-game rebuild no longer overwrites the running game's libSDL3 (2026-12)
- [wolfi-dev/os#25187](https://github.com/wolfi-dev/os/pull/25187) (task) Added Perl symlink (2024-07)
- [wolfi-dev/os#25103](https://github.com/wolfi-dev/os/pull/25103) chore(gitlab-runner-17.2): Add entrypoint for runner helper (2024-07)
- [wolfi-dev/os#25097](https://github.com/wolfi-dev/os/pull/25097) Package: Kube-metrics-adapter (2024-07)
- [wolfi-dev/os#24285](https://github.com/wolfi-dev/os/pull/24285) Package: gitlab-runner-17.1 bumped epoch and added compat for gitlab-... (2024-07)
- [wolfi-dev/os#23323](https://github.com/wolfi-dev/os/pull/23323) Package: gitlab-runner-17.1 bump epoch + compat + transforms (2024-07)
- [chainguard-images/images#2648](https://github.com/chainguard-images/images/pull/2648) Grafana-rollout-operator: Image with tests (2024-05)
- [wolfi-dev/os#18916](https://github.com/wolfi-dev/os/pull/18916) neuvector-controller-5.3: Added Scripts, Template and symlink (2024-05)
- [wolfi-dev/os#18726](https://github.com/wolfi-dev/os/pull/18726) grafana-rollout-operator-0.14: new package (2024-05)
- [wolfi-dev/os#18358](https://github.com/wolfi-dev/os/pull/18358) opa: new package (2024-05)
- [wolfi-dev/os#17841](https://github.com/wolfi-dev/os/pull/17841) neuvector-controller-5.3: New package (2024-04)
- [chainguard-images/images#2502](https://github.com/chainguard-images/images/pull/2502) Added Node feature discovery Public Image (2024-04)
- [endoflife-date/endoflife.date#4975](https://github.com/endoflife-date/endoflife.date/pull/4975) New product Node-feature-discovery (2024-05)
- [wolfi-dev/os#16702](https://github.com/wolfi-dev/os/pull/16702) node-feature-discovery-0.15: new package (2024-04)
- [wolfi-dev/os#15805](https://github.com/wolfi-dev/os/pull/15805) Renamed Grafana Package Yaml to 14 (2024-03)
- [chainguard-images/images#2393](https://github.com/chainguard-images/images/pull/2393) Added TESTING.md to nfs-subdir-ext-provisioner (2024-03)
- [chainguard-dev/cve-bliss#12](https://github.com/chainguard-dev/cve-bliss/pull/12) Added comparisons to MD file (2024-03)
<!-- UPSTREAM:END -->

</details>

#### Toolbox

<table>
<tr><td><b>Supply chain</b></td><td>Melange, apko, Wolfi, SBOM (Syft/CycloneDX), Cosign/Sigstore, SLSA, Binary Authorization</td></tr>
<tr><td><b>Platform</b></td><td>Kubernetes, Helm, Istio, ArgoCD, Terraform, AWS/GCP/Azure</td></tr>
<tr><td><b>Backend & mobile</b></td><td>TypeScript/Node.js, NestJS, PostgreSQL/PostGIS, Redis, React Native</td></tr>
<tr><td><b>DevSecOps</b></td><td>Semgrep, ZAP, osv-scanner, Grype, DefectDojo, Vault</td></tr>
<tr><td><b>AI & agents</b></td><td>MCP, LLM apps, evals, multi-agent review</td></tr>
</table>

<table>
<tr>
<td width="50%" valign="top">

#### Earlier

**Freelance, 2023-25**: zero-CVE FIPS and non-FIPS images across 20+ Wolfi packages for Chainguard. For Swym, rebuilt Clojure images on Wolfi and moved apps from spot VMs to Kubernetes with ArgoCD (50% lower operating cost). Also a serverless CI/CD on ECS Fargate that cut infrastructure cost by 60%.

**Deloitte Digital, 2018-23**: rose to DevSecOps lead for banking, government and healthcare clients. Cut new-project pipeline onboarding from days to hours with golden repos and standard CI/CD templates, and built the infrastructure behind Sanjeevani Pariyojana, a COVID-era healthcare platform on EKS at a 99.99% SLO.

</td>
<td width="50%" valign="top">

#### Speaking

- "0 CVE Images and Supply Chain Security with Chainguard", 10th World DevOps Summit, Bengaluru
- "DevSecOps: How to Implement Secure Practices in CI/CD Pipelines, as well as Cluster Monitoring Tools", 9th World DevOps Summit, Bengaluru

<sub>When bored: k3s on a Nintendo Switch. Under the hood it's just an ARM box with a screen.</sub>

</td>
</tr>
</table>

---

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Pyronewbic/Pyronewbic/output/github-snake-dark.svg">
  <img alt="snake eating the contribution graph" src="https://raw.githubusercontent.com/Pyronewbic/Pyronewbic/output/github-snake.svg">
</picture>

</div>
