# Everything wzeng.dev has in Cloudflare DNS. Change it here, then run:
#
#   tofu plan     shows what would change
#   tofu apply    changes it
#
# Both need CLOUDFLARE_API_TOKEN, a token that can edit DNS for wzeng.dev.

terraform {
  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 5.0"
    }
  }
}

data "cloudflare_zone" "wzeng" {
  filter = { name = "wzeng.dev" }
}

locals {
  zone = data.cloudflare_zone.wzeng.zone_id

  # The tunnel to the mini. machines/mini/cloudflared.yml decides where each name goes.
  mini = "838de56a-1ef4-4b67-a01a-6ae859f3db2f.cfargotunnel.com"
}

# ---- services on the mini ----

resource "cloudflare_dns_record" "mini" {
  for_each = toset(["ai", "cloud"])

  zone_id = local.zone
  name    = "${each.key}.wzeng.dev"
  type    = "CNAME"
  content = local.mini
  proxied = true
  ttl     = 1
}

# ---- website, on Vercel ----

resource "cloudflare_dns_record" "website" {
  zone_id = local.zone
  name    = "wzeng.dev"
  type    = "A"
  content = "76.76.21.21"
  proxied = false
  ttl     = 1
}

resource "cloudflare_dns_record" "www" {
  zone_id = local.zone
  name    = "www.wzeng.dev"
  type    = "CNAME"
  content = "cname.vercel-dns.com"
  proxied = false
  ttl     = 1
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
  ttl      = 1
}

resource "cloudflare_dns_record" "mail_senders" {
  zone_id = local.zone
  name    = "wzeng.dev"
  type    = "TXT"
  content = "\"v=spf1 include:_spf.porkbun.com ~all\""
  proxied = false
  ttl     = 1
}
