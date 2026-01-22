# 🏠 Eldorado Guest Inquiry Assistant

AI-powered guest screening and response generation for Eldorado Home Rentals.

**Live Demo:** [Coming Soon]

## Overview

This tool helps Eldorado Home Rentals prioritize and respond to guest inquiries by:

- **Instant Guest Scoring** — Automatically scores inquiries 1-10 based on fit and revenue potential
- **Risk Detection** — Flags party risks, vague inquiries, and red flags
- **Property Matching** — Recommends the best property for each guest
- **Response Drafting** — Generates personalized, on-brand responses
- **Revenue Optimization** — Identifies upsell opportunities (photo shoots, extended stays)

## Properties

| Property | Style | Best For |
|----------|-------|----------|
| **Eldorado Ln** | Resort-style with pool | Families, photo shoots |
| **Katie Ave** | Modern smart home | Professionals, small groups |
| **Runestone St** | Japanese wabi-sabi | Creatives, couples, influencers |

## Guest Scoring

| Score | Priority | Guest Type |
|-------|----------|------------|
| 9-10 | 🌟 High | Long-term, corporate, photo shoots |
| 7-8 | 🌟 High | Mid-term, professionals, families |
| 5-6 | 👍 Medium | Week stays, small groups |
| 3-4 | ⚠️ Low | Weekends, larger groups |
| 1-2 | 🚩 Decline | Party signals, red flags |

## Local Development

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deployment

1. Push to GitHub
2. Deploy on Streamlit Cloud
3. Embed in Squarespace via iframe

## Squarespace Embed Code

```html
<div style="width:100%;height:800px;border-radius:12px;overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.1);">
  <iframe 
    src="YOUR_STREAMLIT_URL?embedded=true"
    style="width:100%;height:100%;border:none;"
    title="Guest Inquiry Assistant"
  ></iframe>
</div>
```

## About

Built by Michael Zhang for Eldorado Home Rentals.

- Website: [eldoradohomerentals.com](https://www.eldoradohomerentals.com)
- Email: eldoradohomerentals@gmail.com
