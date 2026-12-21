#!/usr/bin/env bash
# Publish the static site only. Do not expose source files, Git metadata or secrets.
set -euo pipefail
cd "$(dirname "$0")/.."
export AWS_REGION=us-east-1 AWS_PAGER=""
stack=vloremia-dermivoya-prod
resources=$(aws cloudformation describe-stack-resources --stack-name "$stack" --output json)
bucket=$(jq -er '.StackResources[]|select(.LogicalResourceId=="Website")|.PhysicalResourceId' <<<"$resources")
cdn=$(jq -er '.StackResources[]|select(.LogicalResourceId=="CDN")|.PhysicalResourceId' <<<"$resources")
[[ "$bucket" == vloremia-dermivoya-prod-* && "$cdn" == E* ]] || exit 1

stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
mkdir -p "$stage"/{assets,privacy,support}
cp index.html styles.css site.js favicon.png robots.txt sitemap.xml 404.html "$stage/"
cp assets/{OFL.txt,home.webp,icon.png,inter-latin.woff2,journal.webp,portrait.webp,products.webp,scan.webp} "$stage/assets/"
for page in privacy support; do
  grep -q 'mailto:support@realboss.ai' "$page/index.html"
  cp "$page/index.html" "$stage/$page/index.html"
  cp "$page/index.html" "$stage/$page.html"
done
aws s3 sync "$stage/assets/" "s3://$bucket/assets/" --cache-control 'public,max-age=86400' --only-show-errors
aws s3 sync "$stage/" "s3://$bucket/" --exclude 'assets/*' --cache-control 'public,max-age=0,must-revalidate' --only-show-errors
if [[ "${1:-}" != '--initial' ]]; then
  id=$(aws cloudfront create-invalidation --distribution-id "$cdn" --paths '/*' --query 'Invalidation.Id' --output text)
  aws cloudfront wait invalidation-completed --distribution-id "$cdn" --id "$id"
fi
