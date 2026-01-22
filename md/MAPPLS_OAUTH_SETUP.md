# Mappls OAuth2 Setup - Credential Verification

## Error Encountered
```
"error":"invalid_client","error_description":"Bad client credentials"
```

This means the ClientId or ClientSecret in `.env` is incorrect.

## How to Fix

1. Go to: https://auth.mappls.com/console
2. Navigate to: **Saarathi web** → **Credentials** tab
3. Look for the **KeyPair** section (not REST/Map SDK Key)
4. You should see:
   - **ClientId**: (looks like a long string)
   - **Client Secret**: (looks like a long string)

## ⚠️ Important Notes

The screenshot shows partially masked credentials:
- ClientId: `96dH2V7sAuvAcmUiF03ZZLwsB3WbHF0G...` (truncated)
- Client Secret: `lfFxI5Eg-s4_wC4ReCQ7Xjry8pHW-dYdau...` (truncated)

### Copy the FULL untruncated values:

1. Click on the ClientId field → Click copy icon
2. Update `.env`:
   ```env
   MAPPLS_CLIENT_ID=<PASTE_FULL_VALUE_HERE>
   ```

3. Click on the Client Secret field → Click copy icon
4. Update `.env`:
   ```env
   MAPPLS_CLIENT_SECRET=<PASTE_FULL_VALUE_HERE>
   ```

5. Save `.env` file

6. Test:
   ```bash
   py .\manage.py import_mappls_temples --radius 10
   ```

## Debug Info
- OAuth Token URL: https://outpost.mappls.com/api/security/oauth/token
- Expected Flow: Client Credentials OAuth2 → Get Access Token → Call Nearby API
- Current Status: ❌ Invalid client credentials

---

If you continue to get 401 errors after updating:
1. Verify credentials are copied COMPLETELY (no truncation)
2. Check for extra spaces before/after
3. Contact Mappls support if credentials are correct but still fail
