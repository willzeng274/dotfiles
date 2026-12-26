# Every DNS record of wzeng.dev. Change it here, then run on the mini:
#
#   export CLOUDFLARE_API_TOKEN=$(cat ~/.cloudflare-dns-token)
#   tofu plan     shows what would change
#   tofu apply    changes it
#
# The token is also in 1Password, "Cloudflare DNS token for wzeng.dev".
# What OpenTofu knows about the records is in terraform.tfstate on the mini.

terraform {
  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 5.0"
    }
  }
}

locals {
  zone      = "53c92bc9e7cc95df6f48ec97b26229a3"
  automatic = 1 # Cloudflare's value for a TTL it picks itself

  # The tunnel to the mini. machines/mini/cloudflared.yml decides where each name goes.
  mini = "838de56a-1ef4-4b67-a01a-6ae859f3db2f.cfargotunnel.com"

  vercel_ip   = "76.76.21.21"
  vercel_name = "cname.vercel-dns.com"
}

# ---- services on the mini ----

resource "cloudflare_dns_record" "mini" {
  for_each = toset(["ai", "cloud"])

  zone_id = local.zone
  name    = "${each.key}.wzeng.dev"
  type    = "CNAME"
  content = local.mini
  proxied = true
  ttl     = local.automatic
}

# ---- websites on Vercel ----

resource "cloudflare_dns_record" "website" {
  zone_id = local.zone
  name    = "wzeng.dev"
  type    = "A"
  content = local.vercel_ip
  proxied = false
  ttl     = local.automatic
}

resource "cloudflare_dns_record" "vercel_by_ip" {
  for_each = toset([
    "cecret-santa", "ece203", "ece207", "ece208", "ece224", "ece252", "faith", "legacy", "study", "whoop",
  ])

  zone_id = local.zone
  name    = "${each.key}.wzeng.dev"
  type    = "A"
  content = local.vercel_ip
  proxied = false
  ttl     = local.automatic
}

# Newer Vercel projects get a name of their own.
resource "cloudflare_dns_record" "vercel_by_name" {
  for_each = {
    adventure               = local.vercel_name
    capital-quest           = local.vercel_name
    chesser                 = local.vercel_name
    fanum-diddler-horse-tax = "6b4b908992f5c4b7.vercel-dns-017.com"
    gemini                  = local.vercel_name
    ghostandcakes           = local.vercel_name
    portfolio               = "4242ea7dbf23cbe4.vercel-dns-017.com"
    ramp                    = "704d12748549f70e.vercel-dns-017.com"
    rat                     = local.vercel_name
    shopivy                 = local.vercel_name
    slimshady               = "4362d04b7d2a9570.vercel-dns-017.com"
    tadpole                 = local.vercel_name
    test                    = local.vercel_name
    www                     = local.vercel_name
  }

  zone_id = local.zone
  name    = "${each.key}.wzeng.dev"
  type    = "CNAME"
  content = each.value
  proxied = false
  ttl     = local.automatic
}

resource "cloudflare_dns_record" "vercel_ownership" {
  zone_id = local.zone
  name    = "_vercel.wzeng.dev"
  type    = "TXT"
  content = "\"vc-domain-verify=slimshady.wzeng.dev,ea58b3bab474aefa2d2e\""
  proxied = false
  ttl     = local.automatic
}

# ---- other servers ----

resource "cloudflare_dns_record" "chesser_backend" {
  zone_id = local.zone
  name    = "chesser-backend.wzeng.dev"
  type    = "A"
  content = "146.235.194.76"
  proxied = false
  ttl     = local.automatic
}

# ---- email forwarding, through Porkbun ----

resource "cloudflare_dns_record" "mail" {
  for_each = { "fwd1.porkbun.com" = 10, "fwd2.porkbun.com" = 20 }

  zone_id  = local.zone
  name     = "wzeng.dev"
  type     = "MX"
  content  = each.key
  priority = each.value
  proxied  = false
  ttl      = local.automatic
}

resource "cloudflare_dns_record" "mail_senders" {
  zone_id = local.zone
  name    = "wzeng.dev"
  type    = "TXT"
  content = "\"v=spf1 include:_spf.porkbun.com ~all\""
  proxied = false
  ttl     = local.automatic
}
