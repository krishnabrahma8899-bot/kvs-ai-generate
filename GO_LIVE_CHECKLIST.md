# KVS AI Geol - Go-Live Checklist

## Before taking real payments
- [ ] Create Razorpay account, complete KYC
- [ ] Add LIVE keys in Render environment: RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET
- [ ] Set Razorpay webhook URL: https://kvs-ai-generate.onrender.com/api/billing/webhook
- [ ] Add RAZORPAY_WEBHOOK_SECRET in Render environment
- [ ] Test one small live payment (Rs 199 plan) and check Billing + invoice
- [ ] Confirm refund flow works from Razorpay dashboard

## Accounts and email
- [ ] Create Google OAuth client, add GOOGLE_CLIENT_ID in Render environment
- [ ] Add SMTP settings (SMTP_HOST, SMTP_USER, SMTP_PASSWORD) for verification/reset emails
- [ ] Change owner APP_PASSWORD to a strong password only you know

## Video generation (real AI)
- [ ] Add video API key (Kling/Veo/Runway) in Render environment
- [ ] Check credit pricing in backend/config/limits.json covers API cost
- [ ] Test one full paid video end to end

## Domain and hosting
- [ ] Optional: buy a domain (e.g. kvsgeol.com) and connect it in Render
- [ ] HTTPS is automatic on Render - verify the padlock shows
- [ ] Consider a paid Render plan when users grow (free plan sleeps when idle)
- [ ] Move storage to S3/PostgreSQL before scaling (free storage is temporary)

## Play Store
- [ ] Create Google Play developer account ($25 one-time)
- [ ] Privacy Policy URL: your app Privacy page
- [ ] App screenshots, description with keywords, feature graphic
- [ ] Closed test with 12 testers for 14 days (new personal accounts)

## Ads (only after payments are live)
- [ ] Start with a small daily budget, measure cost per signup
- [ ] Send ads to the landing page, not directly to signup
