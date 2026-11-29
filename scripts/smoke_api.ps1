# Smoke test EShop backend API (Windows PowerShell 5.1+)
# Chay: powershell -ExecutionPolicy Bypass -File scripts\smoke_api.ps1
$Base = "http://localhost:3000"
$ErrorActionPreference = "Stop"

# 1) Login -> lay token
$loginBody = @{ email = "test@eshop.com"; password = "Test1234!" } | ConvertTo-Json
$login = Invoke-RestMethod -Uri "$Base/api/login" -Method Post -ContentType "application/json" -Body $loginBody
"== 1. LOGIN"; $login | ConvertTo-Json -Depth 3

# 2) Luu token vao header
$token = $login.token
$auth  = @{ Authorization = "Bearer $token" }
"== 2. TOKEN: $($token.Substring(0,20))..."

# 3) Danh sach san pham
$products = Invoke-RestMethod -Uri "$Base/api/products" -Method Get
"== 3. GET /api/products -> $($products.Count) san pham"; $products | Select-Object -First 3 | Format-Table id, name, price

# 4) Chi tiet san pham 1
$p1 = Invoke-RestMethod -Uri "$Base/api/products/1" -Method Get
"== 4. GET /api/products/1"; $p1 | ConvertTo-Json

# 5) Them vao gio
$cartBody = @{ id = $p1.id; name = $p1.name; price = [double]$p1.price; quantity = 2 } | ConvertTo-Json
"== 5. POST /api/cart"; Invoke-RestMethod -Uri "$Base/api/cart" -Method Post -Headers $auth -ContentType "application/json" -Body $cartBody | ConvertTo-Json
"   GET /api/cart"; $cart = Invoke-RestMethod -Uri "$Base/api/cart" -Headers $auth
ConvertTo-Json -InputObject @($cart) -Depth 3   # tranh PS 5.1 boc mang thanh {value,Count}
"   -> so dong trong gio: $(@($cart).Count)"

# 6) Checkout
$total = [double]$p1.price * 2
$checkoutBody = @{ total_amount = $total; shipping_address = "123 Le Loi, Q1, TP.HCM" } | ConvertTo-Json
"== 6. POST /api/checkout"; Invoke-RestMethod -Uri "$Base/api/checkout" -Method Post -Headers $auth -ContentType "application/json" -Body $checkoutBody | ConvertTo-Json
