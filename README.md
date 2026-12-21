# Dermivoya website

A static landing page with a four-screen app tour, privacy policy and support guide. There are no external scripts, analytics, cookies or forms. Update the release status and store links when the app is available.

## Store URLs

| Field | Value |
| --- | --- |
| Marketing website | https://dermivoya.realboss.ai/ |
| Apple and Google privacy policy | https://dermivoya.realboss.ai/privacy/ |
| Apple Support URL and Google Play developer support website | https://dermivoya.realboss.ai/support/ |
| Support email | support@realboss.ai |

Keep the public policy, support content, in-app disclosures and store declarations aligned with the current release. The two document URLs return static HTML without authentication or JavaScript.

## Local preview

Run `python3 -m http.server 8080 --bind 127.0.0.1` from this directory and open [the local preview](http://127.0.0.1:8080/). Serve the site at the host root. No build step is needed.

## Production

The CloudFormation stack `vloremia-dermivoya-prod` in us-east-1 owns a private versioned S3 bucket, origin access control, a CloudFront distribution and Route 53 A and AAAA aliases. The stack uses the existing RealBoss wildcard certificate and shared viewer-request function. The function maps directory URLs to their index files. Missing pages return HTTP 404. Previous S3 object versions are retained for 90 days.

To publish a reviewed site revision, select the authorised AWS profile in the environment. Run from the repository root with AWS CLI v2, Bash, jq and Python 3 available.

```sh
bash infra/publish.sh
python3 infra/verify.py
```

The script uploads an explicit list of public files and invalidates CloudFront. It also uploads copies for the original .html links. A Git push alone does not publish to AWS. To roll back content, republish a known good Git revision, then verify the pages. The verifier checks anonymous HTTPS status, content against this checkout, expected contact and deletion text, assets and the 404 page.

For infrastructure changes, use `infra/site.yml` and retain the existing parameter values, including `PublishDns=yes` on the live stack. For a new environment, supply the ACM certificate ARN, CloudFront function ARN and hosted zone ID. Initially leave DNS disabled, run `bash infra/publish.sh --initial`, verify the distribution hostname and certificate, then enable DNS. Do not change shared resources to deploy this site.

## Assets

The campaign portrait and Dermivoya mark were generated for the project. The app tour uses rendered Dermivoya screens with fictional journal data. The scanner demonstration includes a portrait by Gus Tu Njana via Unsplash. Inter is distributed under the [SIL Open Font License](assets/OFL.txt).
