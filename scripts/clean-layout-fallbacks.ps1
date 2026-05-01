# Clean layout.css color fallbacks — move theme-specific values to presets
$content = Get-Content 'frontend/src/styles/layout.css' -Raw

# ===== 1. sidebar area =====
$content = $content -replace 'color: var\(--sidebar-foreground, var\(--color-text-inverse, #ecf3fa\)\);', 'color: var(--sidebar-foreground);'
$content = $content -replace 'background: var\(--sidebar-bg, linear-gradient\(180deg, rgba\(26, 47, 69, 0\.98\) 0%, rgba\(18, 36, 55, 0\.99\) 100%\)\);', 'background: var(--sidebar-bg);'
$content = $content -replace 'border-right: 1px solid var\(--sidebar-border, rgba\(167, 211, 247, 0\.08\)\);', 'border-right: 1px solid var(--sidebar-border);'
$content = $content -replace 'box-shadow: inset -1px 0 0 rgba\(255, 255, 255, 0\.04\);', 'box-shadow: var(--sidebar-box-shadow, none);'
$content = $content -replace '-webkit-backdrop-filter: blur\(16px\);', '-webkit-backdrop-filter: var(--sidebar-backdrop-filter, blur(16px));'
$content = $content -replace 'backdrop-filter: blur\(16px\);', 'backdrop-filter: var(--sidebar-backdrop-filter, blur(16px));'

# ===== 2. brand-panel =====
$content = $content -replace 'border: 1px solid var\(--brand-panel-border, rgba\(170, 215, 248, 0\.1\)\);', 'border: 1px solid var(--brand-panel-border);'
$content = $content -replace 'color: var\(--brand-title-color, rgba\(240, 247, 253, 0\.96\)\);', 'color: var(--brand-title-color);'
$content = $content -replace 'color: var\(--brand-subtitle-color, rgba\(192, 216, 236, 0\.72\)\);', 'color: var(--brand-subtitle-color);'

# ===== 3. nav-group =====
$content = $content -replace 'border: 1px solid var\(--nav-group-border, rgba\(170, 214, 246, 0\.07\)\);', 'border: 1px solid var(--nav-group-border);'
$content = $content -replace 'background: var\(--nav-group-bg, rgba\(255, 255, 255, 0\.03\)\);', 'background: var(--nav-group-bg);'
$content = $content -replace 'box-shadow: inset 0 1px 0 rgba\(255, 255, 255, 0\.03\);', 'box-shadow: var(--nav-group-box-shadow, none);'

# ===== 4. nav-group-text / nav-caption =====
$content = $content -replace 'color: var\(--nav-group-text, rgba\(198, 219, 236, 0\.62\)\);', 'color: var(--nav-group-text);'

# ===== 5. nav-link =====
$content = $content -replace 'border: 1px solid var\(--nav-link-border, rgba\(170, 212, 244, 0\.04\)\);', 'border: 1px solid var(--nav-link-border);'
$content = $content -replace 'color: var\(--nav-link-color, rgba\(236, 244, 251, 0\.9\)\);', 'color: var(--nav-link-color);'

# nav-link:hover
$content = $content -replace 'border-color: var\(--nav-link-hover-border, rgba\(143, 197, 243, 0\.14\)\);', 'border-color: var(--nav-link-hover-border);'
$content = $content -replace 'background: var\(--nav-link-hover-bg, rgba\(255, 255, 255, 0\.06\)\);', 'background: var(--nav-link-hover-bg);'

# nav-link.router-link-active
$content = $content -replace 'border-color: var\(--nav-link-active-border, rgba\(116, 186, 240, 0\.24\)\);', 'border-color: var(--nav-link-active-border);'
$content = $content -replace 'background: var\(--nav-link-active-bg, linear-gradient\(90deg, rgba\(74, 143, 204, 0\.34\) 0%, rgba\(255, 255, 255, 0\.06\) 100%\)\);', 'background: var(--nav-link-active-bg);'
$content = $content -replace 'box-shadow: var\(--nav-link-active-shadow, 0 12px 24px rgba\(4, 18, 31, 0\.18\), inset 0 1px 0 rgba\(255, 255, 255, 0\.05\)\);', 'box-shadow: var(--nav-link-active-shadow);'

# nav-link-icon
$content = $content -replace 'background: var\(--nav-link-icon-bg, rgba\(255, 255, 255, 0\.08\)\);', 'background: var(--nav-link-icon-bg);'

# nav-link-icon svg
$content = $content -replace 'stroke: var\(--nav-link-icon-stroke, rgba\(236, 244, 251, 0\.6\)\);', 'stroke: var(--nav-link-icon-stroke);'

# nav-link.router-link-active .nav-link-icon
$content = $content -replace 'background: var\(--nav-link-active-icon-bg, linear-gradient\(180deg, rgba\(108, 182, 243, 0\.22\) 0%, rgba\(67, 141, 206, 0\.34\) 100%\)\);', 'background: var(--nav-link-active-icon-bg);'

# ===== 6. nav-group-head =====
$content = $content -replace 'border: 1px solid var\(--nav-group-head-border, rgba\(170, 214, 246, 0\.07\)\);', 'border: 1px solid var(--nav-group-head-border);'
$content = $content -replace 'background: var\(--nav-group-head-bg, rgba\(255, 255, 255, 0\.03\)\);', 'background: var(--nav-group-head-bg);'

# ===== 7. nav-caption-note =====
$content = $content -replace 'color: var\(--nav-group-text-muted, rgba\(198, 219, 236, 0\.45\)\);', 'color: var(--nav-group-text-muted);'

# ===== 8. nav-count =====
$content = $content -replace 'background: var\(--nav-count-bg, rgba\(255, 255, 255, 0\.08\)\);', 'background: var(--nav-count-bg);'
$content = $content -replace 'color: var\(--nav-count-color, rgba\(198, 219, 236, 0\.72\)\);', 'color: var(--nav-count-color);'

# ===== 9. nav-arrow =====
$content = $content -replace 'color: var\(--nav-arrow-color, rgba\(198, 219, 236, 0\.45\)\);', 'color: var(--nav-arrow-color);'

# ===== 10. nav-link-title =====
$content = $content -replace 'color: var\(--nav-link-color, rgba\(236, 244, 251, 0\.9\)\);', 'color: var(--nav-link-color);'

# ===== 11. topbar =====
$content = $content -replace 'border-color: var\(--topbar-hover-accent-border, rgba\(47, 108, 174, 0\.2\)\);', 'border-color: var(--topbar-hover-accent-border);'
$content = $content -replace 'background: var\(--topbar-breadcrumb-hover-bg, rgba\(47, 108, 174, 0\.08\)\);', 'background: var(--topbar-breadcrumb-hover-bg);'
$content = $content -replace 'box-shadow: var\(--topbar-hover-accent-shadow, 0 10px 22px rgba\(47, 108, 174, 0\.14\)\);', 'box-shadow: var(--topbar-hover-accent-shadow);'
$content = $content -replace 'box-shadow: var\(--topbar-hover-accent-shadow, 0 6px 14px rgba\(47, 108, 174, 0\.1\)\);', 'box-shadow: var(--topbar-hover-accent-shadow);'

# ===== 12. topbar-action-danger =====
$content = $content -replace 'border-color: var\(--topbar-action-danger-hover-border, rgba\(191, 74, 49, 0\.18\)\);', 'border-color: var(--topbar-action-danger-hover-border);'
$content = $content -replace 'background: var\(--topbar-action-danger-hover-bg, rgba\(191, 74, 49, 0\.08\)\);', 'background: var(--topbar-action-danger-hover-bg);'

# ===== 13. tab-bar =====
$content = $content -replace 'background: var\(--color-bg-surface, #ffffff\);', 'background: var(--color-bg-surface);'
$content = $content -replace 'border-bottom: 1px solid var\(--color-border-default, #e2e8f0\);', 'border-bottom: 1px solid var(--color-border-default);'
$content = $content -replace 'box-shadow: 0 1px 2px rgba\(0, 21, 41, 0\.04\);', 'box-shadow: var(--tab-bar-shadow, none);'
$content = $content -replace 'color: var\(--color-text-secondary, #64748b\);', 'color: var(--color-text-secondary);'
$content = $content -replace 'background: var\(--color-bg-surface-alt, #f1f5f9\);', 'background: var(--color-bg-surface-alt);'
$content = $content -replace 'color: var\(--color-text-primary, #1e293b\);', 'color: var(--color-text-primary);'
$content = $content -replace 'color: var\(--color-action-primary, #646cff\);', 'color: var(--color-action-primary);'
$content = $content -replace 'background: var\(--color-bg-page, #f7fafc\);', 'background: var(--color-bg-page);'
$content = $content -replace 'background: var\(--color-bg-surface-alt, #e2e8f0\);', 'background: var(--color-bg-surface-alt);'
$content = $content -replace 'border-left: 1px solid var\(--color-border-default, #e2e8f0\);', 'border-left: 1px solid var(--color-border-default);'
$content = $content -replace 'color: var\(--color-text-muted, #94a3b8\);', 'color: var(--color-text-muted);'

# ===== 14. app-footer =====
$content = $content -replace 'border-top: 1px solid var\(--color-border-default, #e2e8f0\);', 'border-top: 1px solid var(--color-border-default);'
$content = $content -replace 'background: var\(--color-bg-surface, #ffffff\);', 'background: var(--color-bg-surface);'
$content = $content -replace 'color: var\(--color-text-muted, #94a3b8\);', 'color: var(--color-text-muted);'

# ===== 15. content =====
$content = $content -replace 'background: var\(--color-bg-page, #f7fafc\);', 'background: var(--color-bg-page);'

[System.IO.File]::WriteAllText('frontend/src/styles/layout.css', $content)
Write-Host 'layout.css fallbacks cleaned'
