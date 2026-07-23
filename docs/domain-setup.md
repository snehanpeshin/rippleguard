# ripplenode.one Domain Setup

## Recommended Public URLs

```text
https://ripplenode.one/          Product website
https://ripplenode.one/app.html  RippleGuard demo app
```

## Domain Positioning

Use `ripplenode.one` as the product home for RippleNode One.

```text
RippleNode One = physical device
RippleGuard = app/dashboard
```

## DNS Options

### Option A: GitHub Pages

Use this if hosting the static site directly from the GitHub repo.

Typical DNS:

```text
A     @      185.199.108.153
A     @      185.199.109.153
A     @      185.199.110.153
A     @      185.199.111.153
CNAME www    snehanpeshin.github.io
```

Then configure the repository Pages custom domain as:

```text
ripplenode.one
```

### Option B: Static Host

Use the DNS records provided by the hosting service. Point the root domain and `www` to the same
deployment.

## Important Local Demo Note

The public website can load from the internet, but live RippleNode One sensor data needs a local
bridge reachable from the phone:

```text
ws://YOUR_LOCAL_COMPUTER_IP:5006
```

The app auto-fills that address based on where the page is opened from. For a public internet site,
you may later want a local pairing screen or native app wrapper.
