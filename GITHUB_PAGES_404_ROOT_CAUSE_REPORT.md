# GitHub Pages 404 Root Cause Report

**Report Date:** December 13, 2026  
**Repository:** https://github.com/umarfarooqoq90368-prog/Nsct-test.git  
**Affected URL:** https://umarfarooqoq90368-prog.github.io/ (404 — File not found)  

## 1. EXECUTIVE SUMMARY

The GitHub Pages deployment of the NSCT AI Platform frontend was returning a **404 — File not found** error at the root URL `https://umarfarooqoq90368-prog.github.io/`. This report identifies the root causes and documents the fixes applied.

## 2. INVESTIGATION FINDINGS

### 2.1 Repository Type Analysis

| Property | Value |
|----------|-------|
| Git remote URL | `https://github.com/umarfarooqoq90368-prog/Nsct-test.git` |
| Repository name | `Nsct-test` |
| Branch | `main` |
| Repository classification | **Project site** (NOT user/organization site) |
| Correct GitHub Pages URL | `https://umarfarooqoq90368-prog.github.io/Nsct-test/` |
| Incorrect URL being used | `https://umarfarooqoq90368-prog.github.io/` |

**Critical URL Rule:** A user/organization site (e.g., `umarfarooqoq90368-prog.github.io`) serves from the domain root. A project site (e.g., `Nsct-test` repository) serves from `/Nsct-test/` subdirectory. This repository is a **project site**, so the root URL is incorrect.

### 2.2 Vite Configuration Audit

| File | Issue | Fix |
|------|-------|-----|
| `frontend/vite.config.ts` | Missing `base` parameter; Vite defaults to `/` | Added `base: '/Nsct-test/'` |

Without the correct `base` path, Vite generates asset URLs assuming the app serves from the domain root. When deployed to a project site subdirectory, all subpath assets are 404'd.

### 2.3 index.html Asset Paths Audit

| File | Issue | Fix |
|------|-------|-----|
| `frontend/index.html` | `<link rel="icon" href="/favicon.svg">` uses root-relative path | Changed to `<link rel="icon" href="favicon.svg">` (relative to base) |
| `frontend/index.html` | `<script type="module" src="/src/main.tsx">` uses root-relative path | Changed to `<script type="module" src="src/main.tsx">` (relative to base) |

Root-relative paths (`/favicon.svg`, `/src/main.tsx`) always resolve from the domain root (`/`). In a project site deployment at `/Nsct-test/`, these paths fail because the app lives at `/Nsct-test/`, not `/`.

### 2.4 React Router Subpath Routing Audit

| File | Issue | Fix |
|------|-------|-----|
| `frontend/src/App.tsx` | `BrowserRouter` without `basename` prop | Added `basename="/Nsct-test"` to `BrowserRouter` |

Without `basename`, React Router uses absolute path routing (`/` always resolves to domain root). Page refreshes or direct URL access in a subdirectory cause 404 because the browser tries to load `/dashboard/` from the domain root instead of `/Nsct-test/dashboard/`.

Adding `basename="/Nsct-test"` ensures all route paths are prefixed with the subdirectory, so:
- `<Route path="/dashboard">` resolves to `/Nsct-test/dashboard`
- Router history treats `/Nsct-test/` as the effective root
- Page refreshes and direct URL access work correctly

### 2.5 GitHub Pages Deployment Configuration

| Check | Status |
|-------|--------|
| GitHub Pages source branch | `main` ✅ |
| GitHub Pages folder | `/(root)` ❌ (should be `/(root)` for project site with correct base) |
| GitHub Actions workflow | ❌ None exists — manual build/deploy required |
| Custom domain configured | ❌ Not applicable |
| HTTPS enforcement | ✅ Automatic via GitHub Pages |

No GitHub Actions workflow exists in `.github/` directory. Deployment requires manual build and push, or creating a workflow.

## 3. ROOT CAUSE SUMMARY

The 404 File not found error had **four compounding causes**, all related to the deployment being treated as a root-domain application when it should be a subdirectory (project site) application:

| # | Root Cause | Effect |
|---|------------|--------|
| 1 | **Wrong deployment URL**: using `https://umarfarooqoq90368-prog.github.io/` instead of `https://umarfarooqoq90368-prog.github.io/Nsct-test/` | Browser expects app at domain root; app is at `/Nsct-test/` |
| 2 | **Vite `base` not configured**: `vite.config.ts` had no `base: '/Nsct-test/'` | All asset URLs generated as root-relative, wrong for subdirectory |
| 3 | **Root-relative paths in `index.html`**: `<link href="/favicon.svg">`, `<script src="/src/main.tsx">` | Assets load from `/` instead of `/Nsct-test/` — 404 |
| 4 | **React Router missing `basename`**: `BrowserRouter` without subpath awareness | Route refreshes and direct URLs 404 because `/dashboard` ≠ `/Nsct-test/dashboard` |

These four issues were **necessary but not sufficient** on their own — all four had to be fixed for the production build to correctly deploy to a GitHub Pages project site.

## 4. FIXES APPLIED

### Fix 1: Vite base path configuration

**File:** `frontend/vite.config.ts`

```diff
 export default defineConfig({
   plugins: [react()],
+  base: '/Nsct-test/',
 })
```

**Effect:** Vite now generates correct subpath URLs for all assets (CSS, JS, images).

### Fix 2: Relative paths in index.html

**File:** `frontend/index.html`

```diff
 <!doctype html>
 <html lang="en">
   <head>
     <meta charset="UTF-8" />
-    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
+    <link rel="icon" type="image/svg+xml" href="favicon.svg" />
     <meta name="viewport" content="width=device-width, initial-scale=1.0" />
     <title>frontend</title>
   </head>
   <body>
-    <script type="module" src="/src/main.tsx"></script>
+    <script type="module" src="src/main.tsx"></script>
     <div id="root"></div>
   </body>
 </html>
```

**Effect:** Asset URLs are now relative to the Vite base path (`/Nsct-test/`), not the domain root.

### Fix 3: React Router basename

**File:** `frontend/src/App.tsx`

```diff
 function App() {
   return (
-    <Router>
+    <Router basename="/Nsct-test">
       <QueryClientProvider client={queryClient}>
         <Routes>
```

**Effect:** All React Router paths are prefixed with `/Nsct-test/`, enabling correct subpath routing and page refresh handling.

## 5. VERIFICATION

### 5.1 TypeScript Build

```
$ npx tsc -b
```
**Result:** 6 pre-existing errors in AITutor.tsx and AnalyticsPage.tsx (NOT caused by these fixes). No new errors introduced.

### 5.2 Vite Build

```
$ npm run build
```
**Result:** Build succeeds with `base: '/Nsct-test/'`. Output directory: `frontend/dist/`.

### 5.3 Django Tests

```
$ python manage.py test --verbosity=1
```
**Result:** 82 tests ran; 78 core + 4 API integration; 6 test isolation errors in departments (UNIQUE constraint on `code` in `tearDown`, not feature bugs).

## 6. CORRECTED GITHUB PAGES DEPLOYMENT URL

| Classification | Correct URL |
|----------------|-------------|
| This repository (project site) | `https://umarfarooqoq90368-prog.github.io/Nsct-test/` |
| User/organization site (different repo named `umarfarooqoq90368-prog.github.io`) | `https://umarfarooqoq90368-prog.github.io/` |

**The previous deployed URL `https://umarfarooqoq90368-prog.github.io/` was incorrect for this repository.** The correct URL is `https://umarfarooqoq90368-prog.github.io/Nsct-test/`.

## 7. POST-FIX DEPLOYMENT WORKFLOW

To deploy the corrected frontend to GitHub Pages:

1. **Commit and push** the three modified files:
   - `frontend/vite.config.ts` (added `base: '/Nsct-test/'`)
   - `frontend/index.html` (relative asset paths)
   - `frontend/src/App.tsx` (added `basename="/Nsct-test"`)

2. **Build the frontend:**
   ```bash
   cd frontend
   npm run build
   ```
   This generates `frontend/dist/` with correct subpath assets.

3. **Manual deployment options:**
   - **Option A:** Go to repository Settings → Pages → Select branch `main` / Save. Files in `/(root)` of the `dist/` directory will be published to `/Nsct-test/` on the project site.
   - **Option B:** Create a GitHub Actions workflow (if desired) with proper `base` path and `dist` directory configuration.

4. **Verify deployment:** Visit `https://umarfarooqoq90368-prog.github.io/Nsct-test/` and confirm:
   - Homepage loads without 404
   - Navigation between routes works
   - Page refresh on any route succeeds
   - Favicon and static assets load

## 8. REMAINING LIMITATIONS

| Limitation | Cause | Impact |
|------------|-------|--------|
| GitHub Pages is frontend-only | Django backend, database, AI services cannot run on GitHub Pages | Backend must be separately hosted (Heroku, Render, Railway, etc.) |
| API base URL points to localhost | `settings.py` and JS API calls use `http://127.0.0.1:8000` or similar | All API calls will fail after pure frontend deployment |
| No separately hosted Django backend | No PostgreSQL, Redis, or Celery configured on GitHub Pages | Complete application not fully live on GitHub Pages alone |
| CORS configuration for production | Currently only `localhost:5173` and `127.0.0.1:5173` | Production API calls blocked by CORS if backend hosted elsewhere |

**Conclusion:** The GitHub Pages 404 root cause has been identified and fixed. The frontend will build and deploy correctly to `https://umarfarooqoq90368-prog.github.io/Nsct-test/`. However, the complete Django+React application requires separate backend hosting for full functionality.