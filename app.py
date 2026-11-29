"""
Ứng dụng web tương tác cho dự án khởi nghiệp học sinh:
"MỘC BÀNG: XÀ PHÒNG ĐẢO SỐ" - Trường THPT Võ Thị Sáu - Côn Đảo.

Chạy ứng dụng:
    pip install flask
    python app.py
Sau đó mở trình duyệt tại http://127.0.0.1:5000
"""

from datetime import datetime
import json
import os
import random
from flask import Flask, Response, jsonify, request
import requests
from datetime import datetime
app = Flask(__name__)

# Bộ nhớ tạm thời phục vụ lưu đơn hàng và trạng thái sưu tầm trong phiên chạy
ORDERS_DB = []


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Mộc Bàng: Xà Phòng Đảo Số | Sinh Thái &amp; Di Sản Côn Đảo</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link
    href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:ital,wght@0,400;0,500;0,600;0,700;0,800;1,400&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap"
    rel="stylesheet"
  />
  <script>
    tailwind.config = {
      theme: {
        extend: {
          fontFamily: {
            sans: ['"Be Vietnam Pro"', '"Plus Jakarta Sans"', 'system-ui', 'sans-serif'],
            display: ['"Plus Jakarta Sans"', '"Be Vietnam Pro"', 'system-ui', 'sans-serif'],
          },
          colors: {
            kraft: {
              50: '#FAF7F2',
              100: '#F5F0E6',
              200: '#EAE1D0',
              300: '#D8CBB3',
            },
            leaf: {
              700: '#234635',
              800: '#2E5A44',
              600: '#3C6E54',
              500: '#4A7C59',
              100: '#E5EFE8',
            },
            coral: {
              500: '#D96B43',
              600: '#BF5630',
              100: '#FBECE6',
            },
            bark: {
              700: '#533A28',
              600: '#6E4E37',
              500: '#8A6448',
            },
          },
          boxShadow: {
            soft: '0 10px 30px -10px rgba(46, 90, 68, 0.12)',
            card: '0 6px 20px -6px rgba(83, 58, 40, 0.08)',
          },
        },
      },
    };
  </script>
  <style>
    html {
      scroll-behavior: smooth;
    }
    body {
      font-family: 'Be Vietnam Pro', 'Plus Jakarta Sans', system-ui, sans-serif;
      background-color: #F5F0E6;
      color: #1F2E26;
      overflow-x: hidden;
    }
    .paper-grain {
      background-image:
        radial-gradient(rgba(74, 124, 89, 0.06) 1px, transparent 0),
        radial-gradient(rgba(110, 78, 55, 0.05) 1px, transparent 0);
      background-size: 28px 28px;
      background-position: 0 0, 14px 14px;
    }
    .sticker-diecut {
      filter: drop-shadow(0 6px 10px rgba(35, 70, 53, 0.16));
      transition: transform 0.25s ease, filter 0.25s ease;
    }
    .sticker-diecut:hover {
      transform: translateY(-4px) rotate(-1.5deg) scale(1.03);
      filter: drop-shadow(0 12px 16px rgba(35, 70, 53, 0.24));
    }
    @keyframes scanLine {
      0% { top: 10%; }
      50% { top: 86%; }
      100% { top: 10%; }
    }
    .scan-beam {
      animation: scanLine 2.6s ease-in-out infinite;
    }
    /* Tùy chỉnh thanh cuộn nhẹ nhàng */
    ::-webkit-scrollbar {
      width: 8px;
      height: 8px;
    }
    ::-webkit-scrollbar-track {
      background: #F5F0E6;
    }
    ::-webkit-scrollbar-thumb {
      background: #C5B79E;
      border-radius: 9999px;
    }
    ::-webkit-scrollbar-thumb:hover {
      background: #4A7C59;
    }
  </style>
</head>
<body class="paper-grain min-h-screen flex flex-col">
  <!-- Thanh thông báo nổi (thay thế hoàn toàn alert/confirm) -->
  <div
    id="toastContainer"
    class="fixed bottom-5 right-5 z-50 flex flex-col gap-2 max-w-sm w-full px-4 sm:px-0 pointer-events-none"
  ></div>

  <!-- Header & Điều hướng 7 phân khu -->
  <header class="sticky top-0 z-40 bg-[#FAF7F2]/95 backdrop-blur-md border-b border-kraft-200 shadow-sm">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex items-center justify-between h-16 lg:h-20 gap-3">
        <!-- Logo thương hiệu -->
        <button
          type="button"
          onclick="navigateTo('home')"
          class="flex items-center gap-3 text-left group focus:outline-none"
        >
          <div class="w-11 h-11 rounded-2xl bg-leaf-800 text-kraft-50 flex items-center justify-center shadow-soft group-hover:bg-leaf-700 transition">
            <!-- Biểu tượng lá bàng cách điệu SVG -->
            <svg class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 21V11" stroke-linecap="round" />
              <path d="M12 13C7.5 13 4 9.8 4 5.5C8.5 5.5 12 8.5 12 13Z" fill="#4A7C59" fill-opacity="0.35" />
              <path d="M12 12C16.5 12 20 9 20 4.5C15.5 4.5 12 7.5 12 12Z" fill="#D96B43" fill-opacity="0.3" />
              <path d="M12 16C8.5 16 6 14 5 11.5" stroke-linecap="round" />
            </svg>
          </div>
          <div>
            <div class="flex items-center gap-2">
              <span class="font-display font-extrabold text-base sm:text-lg tracking-tight text-leaf-800">
                MỘC BÀNG
              </span>
              <span class="hidden sm:inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-semibold bg-coral-100 text-coral-600">
                Đảo Số Côn Đảo
              </span>
            </div>
            <p class="text-[11px] sm:text-xs text-bark-600 font-medium leading-tight">
              Xà Phòng Thiên Nhiên • THPT Võ Thị Sáu
            </p>
          </div>
        </button>

        <!-- Menu điều hướng trên màn hình lớn -->
        <nav class="hidden lg:flex items-center gap-1" aria-label="Điều hướng chính">
          <button data-nav="home" onclick="navigateTo('home')" class="nav-btn px-3 py-2 rounded-xl text-sm font-semibold transition">
            Trang chủ
          </button>
          <button data-nav="info" onclick="navigateTo('info')" class="nav-btn px-3 py-2 rounded-xl text-sm font-semibold transition">
            Nguyên liệu
          </button>
          <button data-nav="consult" onclick="navigateTo('consult')" class="nav-btn px-3 py-2 rounded-xl text-sm font-semibold transition">
            Tư vấn
          </button>
          <button data-nav="journey" onclick="navigateTo('journey')" class="nav-btn px-3 py-2 rounded-xl text-sm font-semibold transition">
            Hành trình
          </button>
          <button data-nav="press" onclick="navigateTo('press')" class="nav-btn px-3 py-2 rounded-xl text-sm font-semibold transition">
            Báo chí
          </button>
          <button data-nav="shop" onclick="navigateTo('shop')" class="nav-btn px-3 py-2 rounded-xl text-sm font-semibold transition flex items-center gap-1.5">
            <span>Mua hàng</span>
            <span id="headerCartBadge" class="px-1.5 py-0.5 text-[11px] font-bold rounded-full bg-coral-500 text-white">0</span>
          </button>
          <button data-nav="souvenir" onclick="navigateTo('souvenir')" class="nav-btn px-3 py-2 rounded-xl text-sm font-semibold transition flex items-center gap-1.5">
            <span>Lưu niệm</span>
            <span id="headerStickerBadge" class="px-1.5 py-0.5 text-[11px] font-bold rounded-full bg-leaf-100 text-leaf-800">0/6</span>
          </button>
        </nav>

        <!-- Nút giỏ hàng nhanh & menu mobile -->
        <div class="flex items-center gap-2">
          <button
            type="button"
            onclick="navigateTo('shop')"
            class="lg:hidden relative p-2.5 rounded-xl bg-kraft-100 text-leaf-800 border border-kraft-200 hover:bg-kraft-200 transition"
            aria-label="Giỏ hàng"
          >
            <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
            </svg>
            <span id="mobileCartBadge" class="absolute -top-1 -right-1 w-5 h-5 rounded-full bg-coral-500 text-white text-[11px] font-bold flex items-center justify-center">0</span>
          </button>

          <button
            type="button"
            id="mobileMenuToggle"
            onclick="toggleMobileMenu()"
            class="lg:hidden p-2.5 rounded-xl bg-leaf-800 text-kraft-50 hover:bg-leaf-700 transition"
            aria-label="Mở menu"
          >
            <svg id="menuIconOpen" class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M4 6h16M4 12h16M4 18h16" />
            </svg>
            <svg id="menuIconClose" class="w-5 h-5 hidden" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
      </div>

      <!-- Menu thả xuống trên điện thoại / máy tính bảng -->
      <div id="mobileMenuPanel" class="lg:hidden hidden pb-4 pt-1 border-t border-kraft-200">
        <div class="grid grid-cols-2 sm:grid-cols-3 gap-2 pt-2">
          <button data-nav="home" onclick="navigateTo('home'); closeMobileMenu();" class="nav-btn px-3 py-2.5 rounded-xl text-sm font-semibold text-left transition">
            1. Trang chủ
          </button>
          <button data-nav="info" onclick="navigateTo('info'); closeMobileMenu();" class="nav-btn px-3 py-2.5 rounded-xl text-sm font-semibold text-left transition">
            2. Nguyên liệu
          </button>
          <button data-nav="consult" onclick="navigateTo('consult'); closeMobileMenu();" class="nav-btn px-3 py-2.5 rounded-xl text-sm font-semibold text-left transition">
            3. Tư vấn &amp; AI
          </button>
          <button data-nav="journey" onclick="navigateTo('journey'); closeMobileMenu();" class="nav-btn px-3 py-2.5 rounded-xl text-sm font-semibold text-left transition">
            4. Hành trình
          </button>
          <button data-nav="press" onclick="navigateTo('press'); closeMobileMenu();" class="nav-btn px-3 py-2.5 rounded-xl text-sm font-semibold text-left transition">
            5. Báo chí
          </button>
          <button data-nav="shop" onclick="navigateTo('shop'); closeMobileMenu();" class="nav-btn px-3 py-2.5 rounded-xl text-sm font-semibold text-left transition">
            6. Mua hàng
          </button>
          <button data-nav="souvenir" onclick="navigateTo('souvenir'); closeMobileMenu();" class="nav-btn col-span-2 sm:col-span-1 px-3 py-2.5 rounded-xl text-sm font-semibold text-left transition">
            7. Lưu niệm &amp; Camera
          </button>
        </div>
      </div>
    </div>
  </header>

  <!-- Nội dung chính của 7 phân khu -->
  <main class="flex-grow max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-10">

    <!-- ===================================================================== -->
    <!-- 1. TRANG CHỦ                                                          -->
    <!-- ===================================================================== -->
    <section id="view-home" class="page-view space-y-12">
      <!-- Hero Banner -->
      <div class="relative overflow-hidden rounded-3xl bg-gradient-to-br from-leaf-800 via-leaf-600 to-bark-700 text-kraft-50 p-6 sm:p-10 lg:p-14 shadow-soft">
        <div class="absolute -right-16 -top-16 w-72 h-72 rounded-full bg-leaf-500/25 blur-2xl pointer-events-none"></div>
        <div class="absolute -left-16 -bottom-20 w-80 h-80 rounded-full bg-coral-500/20 blur-2xl pointer-events-none"></div>

        <div class="relative grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          <div class="lg:col-span-7 space-y-5">
            <div class="inline-flex flex-wrap items-center gap-2 px-3.5 py-1.5 rounded-full bg-white/15 backdrop-blur text-xs sm:text-sm font-medium text-kraft-50">
              <span>🌿 Dự án Khởi Nghiệp Học Sinh • THPT Võ Thị Sáu - Côn Đảo</span>
            </div>

            <h1 class="font-display text-3xl sm:text-4xl lg:text-5xl font-extrabold leading-tight tracking-tight">
              Mộc Bàng: <span class="text-[#F7B296]">Xà Phòng Đảo Số</span>
            </h1>

            <p class="text-sm sm:text-base lg:text-lg text-kraft-100/95 leading-relaxed max-w-2xl">
              Dòng xà phòng thủ công chiết xuất từ <strong>lá bàng bản địa Côn Đảo</strong> đã được kiểm định chất lượng an toàn, kết hợp bao bì giấy di sản kể chuyện, bộ sticker danh thắng và nền tảng web tương tác Phygital đồng hành cùng hành trình khám phá đảo xanh.
            </p>

            <!-- 3 nút đi nhanh trọng tâm -->
            <div class="flex flex-wrap gap-3 pt-2">
              <button
                type="button"
                onclick="navigateTo('shop')"
                class="px-5 py-3 rounded-2xl bg-coral-500 hover:bg-coral-600 text-white font-bold text-sm sm:text-base shadow-lg transition flex items-center gap-2"
              >
                <span>🛒 Đặt mua Xà Phòng Mộc Bàng</span>
              </button>
              <button
                type="button"
                onclick="navigateTo('journey')"
                class="px-5 py-3 rounded-2xl bg-kraft-50 hover:bg-kraft-100 text-leaf-800 font-bold text-sm sm:text-base transition flex items-center gap-2"
              >
                <span>🗺️ Lập lộ trình Côn Đảo</span>
              </button>
              <button
                type="button"
                onclick="navigateTo('souvenir')"
                class="px-5 py-3 rounded-2xl bg-white/15 hover:bg-white/25 text-white border border-white/25 font-semibold text-sm sm:text-base transition flex items-center gap-2"
              >
                <span>📷 Sưu tầm &amp; Quét Sticker</span>
              </button>
            </div>
          </div>

          <!-- Thẻ minh họa Phygital bên phải -->
          <div class="lg:col-span-5">
            <div class="rounded-3xl bg-[#FAF7F2] text-slate-800 p-5 sm:p-6 shadow-xl border border-kraft-200 space-y-4">
              <div class="flex items-center justify-between border-b border-kraft-200 pb-3">
                <div>
                  <span class="text-xs font-bold uppercase tracking-wider text-coral-500">Phiên bản Phygital</span>
                  <h2 class="font-display font-bold text-lg text-leaf-800">Hộp Xà Phòng Lá Bàng Côn Đảo</h2>
                </div>
                <span class="px-3 py-1 rounded-full bg-leaf-100 text-leaf-800 text-xs font-bold">110.000đ</span>
              </div>

              <!-- Minh họa bánh xà phòng & sticker mini bằng SVG -->
              <div class="grid grid-cols-2 gap-3 items-center">
                <div class="rounded-2xl bg-gradient-to-br from-leaf-100 to-kraft-100 p-4 flex flex-col items-center justify-center border border-leaf-500/20">
                  <svg class="w-24 h-20" viewBox="0 0 120 96" fill="none">
                    <path d="M16 34L62 16L104 34L58 54L16 34Z" fill="#4A7C59" stroke="#2E5A44" stroke-width="2.5" stroke-linejoin="round" />
                    <path d="M16 34V58L58 78V54L16 34Z" fill="#3C6E54" stroke="#2E5A44" stroke-width="2.5" stroke-linejoin="round" />
                    <path d="M58 54V78L104 58V34L58 54Z" fill="#2E5A44" stroke="#234635" stroke-width="2.5" stroke-linejoin="round" />
                    <path d="M60 25C53 25 48 30 48 36C54 36 60 32 60 25Z" fill="#FAF7F2" fill-opacity="0.85" />
                    <path d="M60 25C67 25 72 29 72 35C66 35 60 31 60 25Z" fill="#F7B296" fill-opacity="0.9" />
                  </svg>
                  <span class="text-xs font-semibold text-leaf-800 mt-1">Dịch chiết lá bàng tự nhiên</span>
                </div>

                <div class="space-y-2.5">
                  <div class="rounded-xl bg-kraft-50 p-3 border border-kraft-200">
                    <div class="text-xs font-bold text-bark-600">Kiểm định độc lập</div>
                    <div class="text-xs text-slate-700 mt-0.5">Đạt chuẩn an toàn tại <strong>ĐH Trà Vinh</strong></div>
                  </div>
                  <div class="rounded-xl bg-coral-100/70 p-3 border border-coral-500/20">
                    <div class="text-xs font-bold text-coral-600">Tích hợp mã QR &amp; Sticker</div>
                    <div class="text-xs text-slate-700 mt-0.5">Sưu tầm 6 sticker đổi ưu đãi đảo</div>
                  </div>
                </div>
              </div>

              <div class="flex items-center justify-between text-xs text-bark-600 pt-1">
                <span>✓ Bao bì giấy di sản không nhựa</span>
                <span>✓ Phù hợp mọi loại da</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 4 chỉ số nổi bật từ báo cáo -->
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div class="rounded-2xl bg-[#FAF7F2] p-5 border border-kraft-200 shadow-card">
          <div class="text-2xl sm:text-3xl font-display font-extrabold text-leaf-800">94,2%</div>
          <div class="text-xs sm:text-sm font-semibold text-bark-600 mt-1">Người khảo sát quan tâm</div>
          <p class="text-xs text-slate-600 mt-1">Khảo sát thực tế trên 1.000 người tham gia (72,4% muốn thử ngay).</p>
        </div>

        <div class="rounded-2xl bg-[#FAF7F2] p-5 border border-kraft-200 shadow-card">
          <div class="text-2xl sm:text-3xl font-display font-extrabold text-coral-500">ĐH Trà Vinh</div>
          <div class="text-xs sm:text-sm font-semibold text-bark-600 mt-1">Kiểm định chất lượng an toàn</div>
          <p class="text-xs text-slate-600 mt-1">Kiểm nghiệm vi sinh, kim loại nặng, độ pH và độ an toàn trên da.</p>
        </div>

        <div class="rounded-2xl bg-[#FAF7F2] p-5 border border-kraft-200 shadow-card">
          <div class="text-2xl sm:text-3xl font-display font-extrabold text-leaf-800">6 Sticker</div>
          <div class="text-xs sm:text-sm font-semibold text-bark-600 mt-1">Bộ sưu tập danh thắng đảo</div>
          <p class="text-xs text-slate-600 mt-1">Hỗ trợ camera nhận diện trực tiếp &amp; đổi voucher tại điểm liên kết.</p>
        </div>

        <div class="rounded-2xl bg-[#FAF7F2] p-5 border border-kraft-200 shadow-card">
          <div class="text-2xl sm:text-3xl font-display font-extrabold text-bark-600">99,1%</div>
          <div class="text-xs sm:text-sm font-semibold text-bark-600 mt-1">Yêu thích sticker địa phương</div>
          <p class="text-xs text-slate-600 mt-1">71,9% sẵn sàng sưu tầm sticker nhận ưu đãi khi du lịch tự túc.</p>
        </div>
      </div>

      <!-- Khám phá nhanh 7 phân khu -->
      <div class="space-y-4">
        <div class="flex flex-col sm:flex-row sm:items-end justify-between gap-2">
          <div>
            <span class="text-xs font-bold uppercase tracking-wider text-leaf-600">Hệ sinh thái số Mộc Bàng</span>
            <h2 class="font-display text-2xl sm:text-3xl font-bold text-leaf-800">Trải nghiệm trọn vẹn từ thiên nhiên tới công nghệ</h2>
          </div>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-5">
          <div onclick="navigateTo('info')" class="cursor-pointer group rounded-2xl bg-[#FAF7F2] p-6 border border-kraft-200 hover:border-leaf-500 shadow-card transition">
            <div class="w-11 h-11 rounded-xl bg-leaf-100 text-leaf-800 flex items-center justify-center font-bold text-lg mb-4 group-hover:scale-105 transition">🍃</div>
            <h3 class="font-display font-bold text-lg text-leaf-800 mb-1.5">Nguyên liệu &amp; Kiểm định</h3>
            <p class="text-sm text-slate-600 leading-relaxed">
              Tìm hiểu hoạt chất polyphenol, tannin, flavonoid từ lá bàng Côn Đảo, quy trình chiết xuất kiểm soát pH và giấy kiểm định chất lượng.
            </p>
          </div>

          <div onclick="navigateTo('press')" class="cursor-pointer group rounded-2xl bg-[#FAF7F2] p-6 border border-kraft-200 hover:border-coral-500 shadow-card transition">
            <div class="w-11 h-11 rounded-xl bg-coral-100 text-coral-600 flex items-center justify-center font-bold text-lg mb-4 group-hover:scale-105 transition">📰</div>
            <h3 class="font-display font-bold text-lg text-leaf-800 mb-1.5">Báo chí &amp; Ký ức Lá Bàng</h3>
            <p class="text-sm text-slate-600 leading-relaxed">
              Những câu chuyện sâu sắc về cây bàng Côn Đảo gắn liền với thiên nhiên biển đảo và ký ức kiên cường của người tù Côn Đảo.
            </p>
          </div>

          <div onclick="navigateTo('consult')" class="cursor-pointer group rounded-2xl bg-[#FAF7F2] p-6 border border-kraft-200 hover:border-bark-600 shadow-card transition">
            <div class="w-11 h-11 rounded-xl bg-kraft-200 text-bark-700 flex items-center justify-center font-bold text-lg mb-4 group-hover:scale-105 transition">💬</div>
            <h3 class="font-display font-bold text-lg text-leaf-800 mb-1.5">Tư vấn &amp; Liên hệ nhóm</h3>
            <p class="text-sm text-slate-600 leading-relaxed">
              Hỏi đáp nhanh cùng trợ lý ảo Mộc Bàng và kết nối trực tiếp với nhóm học sinh Trường THPT Võ Thị Sáu - Côn Đảo.
            </p>
          </div>
        </div>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- 2. TRANG THÔNG TIN (NGUYÊN LIỆU & KIỂM ĐỊNH)                          -->
    <!-- ===================================================================== -->
    <section id="view-info" class="page-view hidden space-y-10">
      <div class="rounded-3xl bg-[#FAF7F2] p-6 sm:p-10 border border-kraft-200 shadow-soft">
        <span class="inline-block px-3 py-1 rounded-full text-xs font-bold bg-leaf-100 text-leaf-800 mb-3">
          Khoa học nguyên liệu &amp; An toàn chất lượng
        </span>
        <h2 class="font-display text-2xl sm:text-4xl font-extrabold text-leaf-800">
          Lá Bàng Côn Đảo (<em>Terminalia catappa</em>) &amp; Bao Bì Di Sản
        </h2>
        <p class="text-slate-700 mt-3 max-w-3xl leading-relaxed">
          Thay vì chỉ khai thác hạt bàng rang truyền thống, dự án <strong>Mộc Bàng</strong> nghiên cứu thu hái bền vững lá bàng rụng/tỉa cành hợp lý tại Côn Đảo để chiết xuất hoạt chất sinh học tự nhiên, kết hợp bao bì giấy thân thiện môi trường thay thế nhựa dùng một lần.
        </p>

        <!-- 3 hoạt chất sinh học cốt lõi -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-5 mt-8">
          <div class="rounded-2xl bg-kraft-50 p-5 border border-kraft-200">
            <div class="text-sm font-extrabold text-leaf-800 uppercase tracking-wide">Polyphenol</div>
            <p class="text-sm text-slate-700 mt-2 leading-relaxed">
              Nhóm hợp chất thực vật tự nhiên giúp bảo vệ làn da trước tác nhân oxy hóa từ nắng gió biển đảo, hỗ trợ duy trì vẻ tươi tắn cho da.
            </p>
          </div>

          <div class="rounded-2xl bg-kraft-50 p-5 border border-kraft-200">
            <div class="text-sm font-extrabold text-coral-600 uppercase tracking-wide">Tannin</div>
            <p class="text-sm text-slate-700 mt-2 leading-relaxed">
              Hoạt chất đặc trưng của lá bàng mang lại khả năng kháng khuẩn nhẹ, hỗ trợ làm sạch dịu nhẹ và se bề mặt da sau ngày dài hoạt động ngoài trời.
            </p>
          </div>

          <div class="rounded-2xl bg-kraft-50 p-5 border border-kraft-200">
            <div class="text-sm font-extrabold text-bark-600 uppercase tracking-wide">Flavonoid</div>
            <p class="text-sm text-slate-700 mt-2 leading-relaxed">
              Giúp chống oxy hóa và làm dịu da hiệu quả, mang lại cảm giác êm ái, cân bằng sau khi tắm biển hoặc di chuyển dưới thời tiết Côn Đảo.
            </p>
          </div>
        </div>
      </div>

      <!-- Quy trình thu hái, chiết xuất & phối trộn -->
      <div class="space-y-4">
        <h3 class="font-display text-xl sm:text-2xl font-bold text-leaf-800">Quy trình thu hái &amp; chiết xuất chuẩn hóa</h3>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div class="rounded-2xl bg-[#FAF7F2] p-5 border border-kraft-200 shadow-card">
            <span class="w-8 h-8 rounded-full bg-leaf-800 text-white text-sm font-bold flex items-center justify-center mb-3">1</span>
            <h4 class="font-bold text-leaf-800">Thu hái bền vững</h4>
            <p class="text-xs sm:text-sm text-slate-600 mt-1.5 leading-relaxed">
              Thu gom lá bàng rụng sạch hoặc tỉa cành hợp lý tại Côn Đảo, không gây tổn hại cây mẹ hay hệ sinh thái đảo.
            </p>
          </div>

          <div class="rounded-2xl bg-[#FAF7F2] p-5 border border-kraft-200 shadow-card">
            <span class="w-8 h-8 rounded-full bg-leaf-800 text-white text-sm font-bold flex items-center justify-center mb-3">2</span>
            <h4 class="font-bold text-leaf-800">Sơ chế &amp; làm sạch</h4>
            <p class="text-xs sm:text-sm text-slate-600 mt-1.5 leading-relaxed">
              Rửa sạch tạp chất, sấy khô ở mức nhiệt phù hợp và chuẩn hóa nguyên liệu để hạn chế biến thiên hoạt chất theo mùa.
            </p>
          </div>

          <div class="rounded-2xl bg-[#FAF7F2] p-5 border border-kraft-200 shadow-card">
            <span class="w-8 h-8 rounded-full bg-coral-500 text-white text-sm font-bold flex items-center justify-center mb-3">3</span>
            <h4 class="font-bold text-leaf-800">Chiết xuất kiểm soát</h4>
            <p class="text-xs sm:text-sm text-slate-600 mt-1.5 leading-relaxed">
              Kiểm soát chặt chẽ thông số nhiệt độ, tỷ lệ dung môi và độ pH nhằm giữ trọn vẹn polyphenol, tannin và flavonoid.
            </p>
          </div>

          <div class="rounded-2xl bg-[#FAF7F2] p-5 border border-kraft-200 shadow-card">
            <span class="w-8 h-8 rounded-full bg-bark-600 text-white text-sm font-bold flex items-center justify-center mb-3">4</span>
            <h4 class="font-bold text-leaf-800">Đóng gói bao bì giấy</h4>
            <p class="text-xs sm:text-sm text-slate-600 mt-1.5 leading-relaxed">
              Định hình bánh xà phòng và bọc trong bao bì giấy mỹ thuật kể chuyện di sản + sticker, thay thế nhựa dùng một lần.
            </p>
          </div>
        </div>
      </div>

      <!-- Chứng nhận kiểm định chất lượng tại Đại học Trà Vinh -->
      <div class="rounded-3xl bg-gradient-to-r from-leaf-100 via-[#FAF7F2] to-coral-100/60 p-6 sm:p-8 border border-leaf-500/30 shadow-soft">
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
          <div class="lg:col-span-8 space-y-3">
            <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-leaf-800 text-kraft-50 text-xs font-bold">
              ✓ Đã được cấp giấy kiểm định chất lượng an toàn
            </div>
            <h3 class="font-display text-xl sm:text-2xl font-bold text-leaf-800">
              Kiểm nghiệm tại Trung tâm Phân tích và Kiểm nghiệm Đại học Trà Vinh
            </h3>
            <p class="text-sm sm:text-base text-slate-700 leading-relaxed">
              Sản phẩm mẫu xà phòng Mộc Bàng đã được gửi kiểm nghiệm độc lập và đạt các tiêu chuẩn an toàn theo quy định hiện hành. Khi mở rộng quy mô thương mại, nhóm duy trì kiểm nghiệm định kỳ từng lô và hướng tới gia công OEM đạt chuẩn cGMP.
            </p>
          </div>

          <div class="lg:col-span-4 grid grid-cols-2 gap-3">
            <div class="rounded-2xl bg-white/90 p-3.5 border border-kraft-200">
              <div class="text-xs font-bold text-leaf-800">Giới hạn vi sinh</div>
              <div class="text-xs text-slate-600 mt-1">Đạt chuẩn an toàn</div>
            </div>
            <div class="rounded-2xl bg-white/90 p-3.5 border border-kraft-200">
              <div class="text-xs font-bold text-leaf-800">Kim loại nặng</div>
              <div class="text-xs text-slate-600 mt-1">Trong ngưỡng cho phép</div>
            </div>
            <div class="rounded-2xl bg-white/90 p-3.5 border border-kraft-200">
              <div class="text-xs font-bold text-coral-600">Độ pH cân bằng</div>
              <div class="text-xs text-slate-600 mt-1">Kiểm soát ổn định</div>
            </div>
            <div class="rounded-2xl bg-white/90 p-3.5 border border-kraft-200">
              <div class="text-xs font-bold text-bark-600">Độ an toàn da</div>
              <div class="text-xs text-slate-600 mt-1">Lành tính, thân thiện</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- 3. TRANG TƯ VẤN (CHATBOX + THÔNG TIN LIÊN HỆ DỰ ÁN)                  -->
    <!-- ===================================================================== -->
    <section id="view-consult" class="page-view hidden space-y-8">
      <div>
        <span class="text-xs font-bold uppercase tracking-wider text-leaf-600">Hỗ trợ &amp; Kết nối</span>
        <h2 class="font-display text-2xl sm:text-3xl font-extrabold text-leaf-800">
          Tư vấn trực tuyến cùng Mộc Bàng &amp; Thông tin đội ngũ
        </h2>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <!-- Chatbox tương tác -->
        <div class="lg:col-span-7 rounded-3xl bg-[#FAF7F2] border border-kraft-200 shadow-soft overflow-hidden flex flex-col">
          <div class="bg-leaf-800 text-kraft-50 px-5 py-4 flex items-center justify-between">
            <div class="flex items-center gap-3">
              <div class="w-10 h-10 rounded-2xl bg-leaf-500/30 flex items-center justify-center text-lg">🍃</div>
              <div>
                <div class="font-display font-bold text-sm sm:text-base">Trợ lý Mộc Bàng AI</div>
                <div class="text-xs text-kraft-100/80">Tư vấn thành phần, cách dùng, giá bán, sticker &amp; lịch trình Côn Đảo</div>
              </div>
            </div>
            <span class="inline-flex items-center gap-1.5 text-xs bg-white/15 px-2.5 py-1 rounded-full">
              <span class="w-2 h-2 rounded-full bg-emerald-400"></span> Trực tuyến
            </span>
          </div>

          <!-- Nút câu hỏi gợi ý nhanh -->
          <div class="px-4 py-3 bg-kraft-100/80 border-b border-kraft-200 flex flex-wrap gap-2">
            <button type="button" onclick="sendQuickPrompt('Thành phần lá bàng có tác dụng gì và kiểm định ở đâu?')" class="text-xs font-medium px-3 py-1.5 rounded-full bg-white hover:bg-leaf-100 text-leaf-800 border border-kraft-200 transition">
              Thành phần &amp; kiểm định
            </button>
            <button type="button" onclick="sendQuickPrompt('Giá bán xà phòng Mộc Bàng và cách dùng như thế nào?')" class="text-xs font-medium px-3 py-1.5 rounded-full bg-white hover:bg-leaf-100 text-leaf-800 border border-kraft-200 transition">
              Giá bán &amp; cách dùng
            </button>
            <button type="button" onclick="sendQuickPrompt('Làm sao sưu tầm sticker và đổi voucher tại Côn Đảo?')" class="text-xs font-medium px-3 py-1.5 rounded-full bg-white hover:bg-leaf-100 text-leaf-800 border border-kraft-200 transition">
              Sticker &amp; voucher
            </button>
            <button type="button" onclick="sendQuickPrompt('Gợi ý lịch trình du lịch Côn Đảo tự túc cho mình')" class="text-xs font-medium px-3 py-1.5 rounded-full bg-white hover:bg-leaf-100 text-leaf-800 border border-kraft-200 transition">
              Gợi ý lịch trình
            </button>
          </div>

          <!-- Khung tin nhắn -->
          <div id="chatMessages" class="p-4 sm:p-5 space-y-3.5 h-80 sm:h-96 overflow-y-auto bg-white/60"></div>

          <!-- Ô nhập tin nhắn -->
          <form id="chatForm" onsubmit="handleChatSubmit(event)" class="p-3.5 bg-[#FAF7F2] border-t border-kraft-200 flex gap-2">
            <input
              id="chatInput"
              type="text"
              placeholder="Nhập câu hỏi của bạn về Mộc Bàng hoặc du lịch Côn Đảo..."
              class="flex-grow px-4 py-2.5 rounded-2xl bg-white border border-kraft-300 text-sm focus:outline-none focus:border-leaf-600"
              required
            />
            <button
              type="submit"
              class="px-5 py-2.5 rounded-2xl bg-leaf-800 hover:bg-leaf-700 text-white font-semibold text-sm transition shrink-0"
            >
              Gửi
            </button>
          </form>
        </div>

        <!-- Thông tin liên hệ đại diện dự án & thành viên -->
        <div class="lg:col-span-5 space-y-5">
          <div class="rounded-3xl bg-[#FAF7F2] p-6 border border-kraft-200 shadow-card space-y-4">
            <h3 class="font-display text-lg font-bold text-leaf-800 border-b border-kraft-200 pb-2.5">
              Đại diện dự án &amp; Giáo viên hướng dẫn
            </h3>

            <div class="rounded-2xl bg-leaf-100/70 p-4 border border-leaf-500/20 space-y-1.5">
              <div class="text-xs font-bold uppercase text-coral-600">Trưởng nhóm dự án</div>
              <div class="font-display font-bold text-base text-leaf-800">Nguyễn Bùi Phúc Duyên</div>
              <div class="text-xs sm:text-sm text-slate-700">Lớp 11D • Trường THPT Võ Thị Sáu - Côn Đảo</div>
              <div class="text-xs sm:text-sm text-slate-700">📞 SĐT: <strong>0898503191</strong></div>
              <div class="text-xs sm:text-sm text-slate-700 break-all">✉️ Email: <strong>nguyenbuiphucduyen0110@gmail.com</strong></div>
            </div>

            <div class="rounded-2xl bg-kraft-50 p-4 border border-kraft-200 space-y-1">
              <div class="text-xs font-bold uppercase text-bark-600">Giáo viên hướng dẫn</div>
              <div class="font-bold text-sm sm:text-base text-leaf-800">Đặng Thị Hiếu</div>
              <div class="text-xs sm:text-sm text-slate-700">Giáo viên Trường THPT Võ Thị Sáu - Côn Đảo</div>
              <div class="text-xs sm:text-sm text-slate-700">📞 SĐT: <strong>0336315686</strong></div>
            </div>
          </div>

          <div class="rounded-3xl bg-[#FAF7F2] p-6 border border-kraft-200 shadow-card space-y-3">
            <h3 class="font-display text-lg font-bold text-leaf-800">Danh sách thành viên nhóm (05 thành viên)</h3>
            <ul class="space-y-2.5 text-xs sm:text-sm text-slate-700">
              <li class="p-3 rounded-xl bg-kraft-50 border border-kraft-200 flex justify-between items-center gap-2">
                <div>
                  <span class="font-bold text-leaf-800">1. Nguyễn Bùi Phúc Duyên</span> <span class="text-coral-600 font-semibold">(Trưởng nhóm)</span>
                  <div class="text-xs text-slate-500">Lớp 11D • THPT Võ Thị Sáu - Côn Đảo</div>
                </div>
                <span class="font-semibold text-bark-600 shrink-0">0898503191</span>
              </li>
              <li class="p-3 rounded-xl bg-kraft-50 border border-kraft-200 flex justify-between items-center gap-2">
                <div>
                  <span class="font-bold text-slate-800">2. Trần Ngân Hà</span>
                  <div class="text-xs text-slate-500">Lớp 11B • THPT Võ Thị Sáu - Côn Đảo</div>
                </div>
                <span class="font-semibold text-bark-600 shrink-0">0327665255</span>
              </li>
              <li class="p-3 rounded-xl bg-kraft-50 border border-kraft-200 flex justify-between items-center gap-2">
                <div>
                  <span class="font-bold text-slate-800">3. Nguyễn Ngọc Quỳnh Anh</span>
                  <div class="text-xs text-slate-500">Lớp 11A • THPT Võ Thị Sáu - Côn Đảo</div>
                </div>
                <span class="font-semibold text-bark-600 shrink-0">0984046404</span>
              </li>
              <li class="p-3 rounded-xl bg-kraft-50 border border-kraft-200 flex justify-between items-center gap-2">
                <div>
                  <span class="font-bold text-slate-800">4. Nguyễn Hữu Lộc</span>
                  <div class="text-xs text-slate-500">Lớp 11B • THPT Võ Thị Sáu - Côn Đảo</div>
                </div>
                <span class="font-semibold text-bark-600 shrink-0">0372740785</span>
              </li>
              <li class="p-3 rounded-xl bg-kraft-50 border border-kraft-200 flex justify-between items-center gap-2">
                <div>
                  <span class="font-bold text-slate-800">5. Nguyễn Thị Bích Phượng</span>
                  <div class="text-xs text-slate-500">Lớp 11B • THPT Võ Thị Sáu - Côn Đảo</div>
                </div>
                <span class="font-semibold text-bark-600 shrink-0">0362488495</span>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- 4. TRANG HÀNH TRÌNH (TOUR TỰ TÚC + ĐỊA ĐIỂM/ĂN UỐNG + LỘ TRÌNH CÁ NHÂN) -->
    <!-- ===================================================================== -->
    <section id="view-journey" class="page-view hidden space-y-10">
      <div>
        <span class="text-xs font-bold uppercase tracking-wider text-leaf-600">Du lịch xanh &amp; Cân bằng số</span>
        <h2 class="font-display text-2xl sm:text-3xl font-extrabold text-leaf-800">
          Hành trình khám phá Côn Đảo tự túc
        </h2>
        <p class="text-slate-600 mt-1 text-sm sm:text-base">
          Gợi ý tour tự túc, địa điểm tham quan – ẩm thực – điểm đổi voucher và công cụ cá nhân hóa lộ trình theo sở thích.
        </p>
      </div>

      <!-- Gợi ý tour tự túc 1 ngày / 2N1Đ / 3N2Đ -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div class="rounded-2xl bg-[#FAF7F2] p-6 border border-kraft-200 shadow-card flex flex-col justify-between space-y-4">
          <div class="space-y-2">
            <span class="inline-block px-2.5 py-1 rounded-full text-xs font-bold bg-leaf-100 text-leaf-800">Tour 1 Ngày</span>
            <h3 class="font-display font-bold text-lg text-leaf-800">Nhịp sống đảo xanh &amp; Dấu ấn lịch sử</h3>
            <ul class="text-xs sm:text-sm text-slate-700 space-y-1.5 list-disc pl-4">
              <li>Sáng: Dạo ven biển, ngắm cây bàng cổ thụ &amp; tìm hiểu di tích lịch sử Côn Đảo.</li>
              <li>Trưa: Thưởng thức bữa trưa hải sản địa phương &amp; cà phê sân vườn.</li>
              <li>Chiều: Dừng chân tại điểm liên kết đổi voucher sticker Mộc Bàng &amp; ngắm hoàng hôn.</li>
            </ul>
          </div>
          <button type="button" onclick="applyTourPreset(1, 'Di tích & văn hóa')" class="w-full py-2.5 rounded-xl bg-leaf-100 hover:bg-leaf-800 hover:text-white text-leaf-800 font-semibold text-xs sm:text-sm transition">
            Nạp vào bộ tạo lộ trình (1 ngày)
          </button>
        </div>

        <div class="rounded-2xl bg-[#FAF7F2] p-6 border-2 border-leaf-600 shadow-soft flex flex-col justify-between space-y-4">
          <div class="space-y-2">
            <span class="inline-block px-2.5 py-1 rounded-full text-xs font-bold bg-coral-100 text-coral-600">Phổ biến • 2 Ngày 1 Đêm</span>
            <h3 class="font-display font-bold text-lg text-leaf-800">Cân bằng số giữa rừng &amp; biển Côn Đảo</h3>
            <ul class="text-xs sm:text-sm text-slate-700 space-y-1.5 list-disc pl-4">
              <li>Ngày 1: Khám phá tuyến ven biển, Mũi Cá Mập, thưởng thức ẩm thực đảo &amp; check-in sticker.</li>
              <li>Ngày 2: Đi dạo dưới tán rừng Vườn Quốc gia Côn Đảo, thư giãn giảm thời gian màn hình.</li>
            </ul>
          </div>
          <button type="button" onclick="applyTourPreset(2, 'Thư giãn & cân bằng số')" class="w-full py-2.5 rounded-xl bg-coral-500 hover:bg-coral-600 text-white font-semibold text-xs sm:text-sm transition">
            Nạp vào bộ tạo lộ trình (2 ngày)
          </button>
        </div>

        <div class="rounded-2xl bg-[#FAF7F2] p-6 border border-kraft-200 shadow-card flex flex-col justify-between space-y-4">
          <div class="space-y-2">
            <span class="inline-block px-2.5 py-1 rounded-full text-xs font-bold bg-kraft-200 text-bark-700">Tour 3 Ngày 2 Đêm</span>
            <h3 class="font-display font-bold text-lg text-leaf-800">Hành trình trọn vẹn sinh thái &amp; văn hóa</h3>
            <ul class="text-xs sm:text-sm text-slate-700 space-y-1.5 list-disc pl-4">
              <li>Ngày 1: Di tích lịch sử, không gian ký ức lá bàng &amp; ẩm thực tối.</li>
              <li>Ngày 2: Khám phá Hòn Bảy Cạnh / Vườn Quốc gia &amp; trekking cung đường thiên nhiên.</li>
              <li>Ngày 3: Sưu tầm sticker còn thiếu, đổi ưu đãi đối tác &amp; mua quà lưu niệm xanh.</li>
            </ul>
          </div>
          <button type="button" onclick="applyTourPreset(3, 'Biển đảo & thiên nhiên')" class="w-full py-2.5 rounded-xl bg-leaf-100 hover:bg-leaf-800 hover:text-white text-leaf-800 font-semibold text-xs sm:text-sm transition">
            Nạp vào bộ tạo lộ trình (3 ngày)
          </button>
        </div>
      </div>

      <!-- Danh sách địa điểm, quán ăn/nhà hàng & điểm đổi voucher -->
      <div class="rounded-3xl bg-[#FAF7F2] p-6 sm:p-8 border border-kraft-200 shadow-soft space-y-5">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h3 class="font-display text-xl font-bold text-leaf-800">Địa điểm tham quan, quán ăn &amp; điểm đổi voucher</h3>
            <p class="text-xs sm:text-sm text-slate-600">Lọc nhanh theo nhóm trải nghiệm tại Côn Đảo</p>
          </div>
          <div class="flex flex-wrap gap-2">
            <button type="button" data-place-filter="all" onclick="filterPlaces('all')" class="place-filter-btn px-3.5 py-1.5 rounded-full text-xs font-bold transition">Tất cả</button>
            <button type="button" data-place-filter="sight" onclick="filterPlaces('sight')" class="place-filter-btn px-3.5 py-1.5 rounded-full text-xs font-bold transition">Tham quan</button>
            <button type="button" data-place-filter="food" onclick="filterPlaces('food')" class="place-filter-btn px-3.5 py-1.5 rounded-full text-xs font-bold transition">Quán ăn &amp; Cà phê</button>
            <button type="button" data-place-filter="voucher" onclick="filterPlaces('voucher')" class="place-filter-btn px-3.5 py-1.5 rounded-full text-xs font-bold transition">Điểm đổi voucher</button>
          </div>
        </div>

        <div id="placesGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"></div>
      </div>

      <!-- Công cụ tạo lộ trình cá nhân hóa -->
      <div class="rounded-3xl bg-gradient-to-br from-kraft-100 to-[#FAF7F2] p-6 sm:p-8 border border-kraft-300 shadow-soft space-y-6">
        <div>
          <span class="text-xs font-bold uppercase tracking-wider text-coral-600">Cá nhân hóa thông minh</span>
          <h3 class="font-display text-xl sm:text-2xl font-bold text-leaf-800">
            Tạo lộ trình chuyến đi Côn Đảo của riêng bạn
          </h3>
        </div>

        <form id="itineraryForm" onsubmit="generateCustomItinerary(event)" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 items-end">
          <div>
            <label for="tripDays" class="block text-xs font-bold text-bark-700 mb-1.5">Số ngày chuyến đi</label>
            <select id="tripDays" class="w-full px-3.5 py-2.5 rounded-xl bg-white border border-kraft-300 text-sm font-medium focus:outline-none focus:border-leaf-600">
              <option value="1">1 ngày</option>
              <option value="2" selected>2 ngày 1 đêm</option>
              <option value="3">3 ngày 2 đêm</option>
            </select>
          </div>

          <div>
            <label for="tripInterest" class="block text-xs font-bold text-bark-700 mb-1.5">Sở thích chính</label>
            <select id="tripInterest" class="w-full px-3.5 py-2.5 rounded-xl bg-white border border-kraft-300 text-sm font-medium focus:outline-none focus:border-leaf-600">
              <option value="Biển đảo & thiên nhiên">Biển đảo &amp; thiên nhiên</option>
              <option value="Di tích & văn hóa">Di tích &amp; văn hóa</option>
              <option value="Ẩm thực địa phương">Ẩm thực địa phương</option>
              <option value="Thư giãn & cân bằng số">Thư giãn &amp; cân bằng số</option>
            </select>
          </div>

          <div>
            <label for="tripBudget" class="block text-xs font-bold text-bark-700 mb-1.5">Ngân sách dự kiến</label>
            <select id="tripBudget" class="w-full px-3.5 py-2.5 rounded-xl bg-white border border-kraft-300 text-sm font-medium focus:outline-none focus:border-leaf-600">
              <option value="Tiết kiệm (tự túc gọn nhẹ)">Tiết kiệm (tự túc gọn nhẹ)</option>
              <option value="Vừa phải (thoải mái trải nghiệm)" selected>Vừa phải (thoải mái trải nghiệm)</option>
              <option value="Trọn gói nghỉ dưỡng & quà tặng">Trọn gói nghỉ dưỡng &amp; quà tặng</option>
            </select>
          </div>

          <button
            type="submit"
            class="w-full py-2.5 px-5 rounded-xl bg-leaf-800 hover:bg-leaf-700 text-white font-bold text-sm shadow transition"
          >
            ✨ Sinh lộ trình chi tiết
          </button>
        </form>

        <div id="generatedItinerary" class="space-y-4 pt-2"></div>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- 5. TRANG BÁO CHÍ (CÂU CHUYỆN VỀ LÁ BÀNG & TÙ NHÂN CÔN ĐẢO)           -->
    <!-- ===================================================================== -->
    <section id="view-press" class="page-view hidden space-y-8">
      <div>
        <span class="text-xs font-bold uppercase tracking-wider text-coral-600">Chuyên mục Báo chí &amp; Di sản</span>
        <h2 class="font-display text-2xl sm:text-3xl font-extrabold text-leaf-800">
          Ký ức Lá Bàng &amp; Câu chuyện người tù Côn Đảo
        </h2>
        <p class="text-slate-600 mt-1 text-sm sm:text-base max-w-3xl">
          Giữa hòn đảo thiêng giữa trùng khơi, cây bàng không chỉ che bóng mát cho thiên nhiên sinh thái mà còn đi vào lịch sử như chứng nhân kiên cường của những người tù Côn Đảo.
        </p>
      </div>

      <div id="pressGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"></div>
    </section>

    <!-- ===================================================================== -->
    <!-- 6. TRANG MUA HÀNG (SẢN PHẨM + GIỎ HÀNG + ĐỊA CHỈ + THANH TOÁN)       -->
    <!-- ===================================================================== -->
    <section id="view-shop" class="page-view hidden space-y-8">
      <div>
        <span class="text-xs font-bold uppercase tracking-wider text-leaf-600">Cửa hàng chính thức Mộc Bàng</span>
        <h2 class="font-display text-2xl sm:text-3xl font-extrabold text-leaf-800">
          Đặt mua Xà Phòng Lá Bàng &amp; Quà Tặng Di Sản
        </h2>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        <!-- Danh sách sản phẩm -->
        <div class="lg:col-span-7 space-y-5">
          <div id="productsGrid" class="grid grid-cols-1 sm:grid-cols-2 gap-5"></div>
        </div>

        <!-- Giỏ hàng & Thanh toán -->
        <div class="lg:col-span-5 rounded-3xl bg-[#FAF7F2] p-6 border border-kraft-200 shadow-soft space-y-5">
          <div class="flex items-center justify-between border-b border-kraft-200 pb-3">
            <h3 class="font-display text-lg font-bold text-leaf-800">Giỏ hàng của bạn</h3>
            <span id="cartItemCountLabel" class="text-xs font-bold px-2.5 py-1 rounded-full bg-leaf-100 text-leaf-800">0 sản phẩm</span>
          </div>

          <div id="cartItemsList" class="space-y-3 max-h-64 overflow-y-auto">
            <p class="text-sm text-slate-500 py-6 text-center">Giỏ hàng đang trống. Hãy thêm sản phẩm Mộc Bàng bên cạnh nhé!</p>
          </div>

          <div class="border-t border-kraft-200 pt-4 space-y-2 text-sm">
            <div class="flex justify-between text-slate-600">
              <span>Tạm tính</span>
              <span id="cartSubtotal" class="font-semibold">0đ</span>
            </div>
            <div class="flex justify-between text-slate-600">
              <span>Phí giao hàng dự kiến</span>
              <span id="cartShipping" class="font-semibold">0đ</span>
            </div>
            <div class="flex justify-between text-base font-extrabold text-leaf-800 pt-2 border-t border-kraft-200">
              <span>Tổng thanh toán</span>
              <span id="cartTotal" class="text-coral-600">0đ</span>
            </div>
          </div>

          <!-- Form thông tin nhận hàng & thanh toán -->
          <form id="checkoutForm" onsubmit="submitOrder(event)" class="space-y-3.5 pt-2">
            <h4 class="font-display font-bold text-sm uppercase tracking-wide text-bark-700">Thông tin nhận hàng &amp; thanh toán</h4>

            <div>
              <label for="buyerName" class="block text-xs font-semibold text-slate-700 mb-1">Họ và tên người nhận *</label>
              <input id="buyerName" type="text" required placeholder="VD: Nguyễn Minh Anh" class="w-full px-3.5 py-2 rounded-xl bg-white border border-kraft-300 text-sm focus:outline-none focus:border-leaf-600" />
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label for="buyerPhone" class="block text-xs font-semibold text-slate-700 mb-1">Số điện thoại *</label>
                <input id="buyerPhone" type="tel" required placeholder="09xx xxx xxx" class="w-full px-3.5 py-2 rounded-xl bg-white border border-kraft-300 text-sm focus:outline-none focus:border-leaf-600" />
              </div>
              <div>
                <label for="buyerArea" class="block text-xs font-semibold text-slate-700 mb-1">Khu vực giao hàng *</label>
                <select id="buyerArea" onchange="updateCartSummary()" class="w-full px-3.5 py-2 rounded-xl bg-white border border-kraft-300 text-sm focus:outline-none focus:border-leaf-600">
                  <option value="condao">Tại Côn Đảo (15.000đ)</option>
                  <option value="mainland">Đất liền / Các tỉnh thành (30.000đ)</option>
                </select>
              </div>
            </div>

            <div>
              <label for="buyerAddress" class="block text-xs font-semibold text-slate-700 mb-1">Địa chỉ nhận hàng chi tiết *</label>
              <textarea id="buyerAddress" rows="2" required placeholder="Số nhà, đường, khách sạn/homestay tại Côn Đảo hoặc phường/xã, quận/huyện, tỉnh/thành..." class="w-full px-3.5 py-2 rounded-xl bg-white border border-kraft-300 text-sm focus:outline-none focus:border-leaf-600"></textarea>
            </div>

            <div>
              <label for="paymentMethod" class="block text-xs font-semibold text-slate-700 mb-1">Hình thức thanh toán *</label>
              <select id="paymentMethod" class="w-full px-3.5 py-2 rounded-xl bg-white border border-kraft-300 text-sm focus:outline-none focus:border-leaf-600">
                <option value="Chuyển khoản ngân hàng / Mã QR">Chuyển khoản ngân hàng / Mã QR</option>
                <option value="Thanh toán khi nhận hàng (COD)">Thanh toán khi nhận hàng (COD)</option>
                <option value="Ví điện tử (MoMo / ZaloPay)">Ví điện tử (MoMo / ZaloPay)</option>
              </select>
            </div>

            <button
              type="submit"
              class="w-full py-3 rounded-2xl bg-coral-500 hover:bg-coral-600 text-white font-bold text-sm sm:text-base shadow-md transition"
            >
              Xác nhận đặt hàng
            </button>
          </form>

          <!-- Khung xác nhận đơn hàng gần nhất -->
          <div id="orderConfirmationBox" class="hidden rounded-2xl bg-leaf-100 border border-leaf-500/40 p-4 text-xs sm:text-sm text-leaf-800 space-y-1.5"></div>
        </div>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- 7. TRANG LƯU NIỆM (BỘ STICKER + CAMERA NHẬN DIỆN STICKER)             -->
    <!-- ===================================================================== -->
    <section id="view-souvenir" class="page-view hidden space-y-10">
      <div class="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <span class="text-xs font-bold uppercase tracking-wider text-coral-600">Phygital Collectible &amp; Camera AR</span>
          <h2 class="font-display text-2xl sm:text-3xl font-extrabold text-leaf-800">
            Lưu niệm: Sưu tầm Sticker &amp; Camera nhận diện
          </h2>
          <p class="text-slate-600 mt-1 text-sm sm:text-base">
            Quét sticker bằng camera trực tiếp hoặc thử nhận diện mẫu để mở khóa bộ sưu tập 6 sticker Côn Đảo và đổi voucher ưu đãi.
          </p>
        </div>

        <div class="rounded-2xl bg-[#FAF7F2] px-4 py-3 border border-kraft-200 shadow-card flex items-center gap-4">
          <div>
            <div class="text-xs text-bark-600 font-semibold">Tiến độ sưu tầm</div>
            <div id="stickerProgressText" class="font-display font-extrabold text-lg text-leaf-800">0 / 6 Sticker</div>
          </div>
          <button
            id="claimVoucherBtn"
            type="button"
            onclick="claimVoucherReward()"
            class="px-4 py-2 rounded-xl bg-kraft-200 text-bark-700 font-bold text-xs sm:text-sm transition cursor-not-allowed"
            disabled
          >
            Đổi Voucher
          </button>
        </div>
      </div>

      <!-- Khung Camera nhận diện sticker -->
      <div class="rounded-3xl bg-[#FAF7F2] p-6 sm:p-8 border border-kraft-200 shadow-soft">
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
          <div class="lg:col-span-7 space-y-4">
            <div class="relative rounded-2xl overflow-hidden bg-slate-900 aspect-video flex items-center justify-center border-2 border-leaf-800/30">
              <video id="cameraVideo" autoplay playsinline muted class="w-full h-full object-cover hidden"></video>

              <!-- Trạng thái chờ / giả lập khung ngắm khi chưa bật camera thật -->
              <div id="cameraPlaceholder" class="p-6 text-center text-kraft-50 space-y-3">
                <div class="w-14 h-14 mx-auto rounded-2xl bg-white/10 flex items-center justify-center text-2xl">📷</div>
                <div class="font-display font-bold text-base sm:text-lg">Camera nhận diện Sticker Mộc Bàng</div>
                <p class="text-xs sm:text-sm text-kraft-100/80 max-w-md mx-auto">
                  Bấm <strong>Bật Camera</strong> để dùng camera thiết bị, hoặc bấm <strong>Quét thử nhận diện sticker</strong> để trải nghiệm nhận diện mẫu sticker ngay lập tức.
                </p>
              </div>

              <!-- Khung ngắm & tia quét -->
              <div class="pointer-events-none absolute inset-6 sm:inset-10 border-2 border-dashed border-emerald-300/70 rounded-2xl">
                <div class="scan-beam absolute left-0 right-0 h-0.5 bg-gradient-to-r from-transparent via-emerald-400 to-transparent shadow-[0_0_12px_#34d399]"></div>
              </div>

              <div id="cameraStatusBadge" class="absolute top-3 left-3 px-3 py-1 rounded-full bg-black/60 text-white text-xs font-semibold backdrop-blur">
                Chế độ chờ
              </div>
            </div>

            <!-- Các nút điều khiển camera -->
            <div class="flex flex-wrap gap-2.5">
              <button
                type="button"
                id="btnStartCamera"
                onclick="startStickerCamera()"
                class="px-4 py-2.5 rounded-xl bg-leaf-800 hover:bg-leaf-700 text-white font-bold text-xs sm:text-sm transition"
              >
                🎥 Bật Camera
              </button>
              <button
                type="button"
                id="btnStopCamera"
                onclick="stopStickerCamera()"
                class="px-4 py-2.5 rounded-xl bg-kraft-200 hover:bg-kraft-300 text-bark-700 font-bold text-xs sm:text-sm transition"
              >
                ⏹ Tắt Camera
              </button>
              <button
                type="button"
                onclick="switchCameraFacing()"
                class="px-4 py-2.5 rounded-xl bg-white hover:bg-kraft-100 text-leaf-800 border border-kraft-300 font-semibold text-xs sm:text-sm transition"
              >
                🔄 Đổi camera trước/sau
              </button>
              <button
                type="button"
                onclick="simulateStickerScan()"
                class="px-4 py-2.5 rounded-xl bg-coral-500 hover:bg-coral-600 text-white font-bold text-xs sm:text-sm shadow transition"
              >
                ✨ Quét thử nhận diện sticker
              </button>
            </div>
          </div>

          <!-- Kết quả nhận diện gần nhất -->
          <div class="lg:col-span-5 rounded-2xl bg-kraft-50 p-5 border border-kraft-200 space-y-4">
            <div class="flex items-center justify-between">
              <span class="text-xs font-bold uppercase tracking-wider text-leaf-800">Kết quả nhận diện</span>
              <span class="text-xs text-bark-600 font-medium">Nhận diện mẫu sticker</span>
            </div>

            <div id="recognitionResultCard" class="rounded-2xl bg-white p-4 border border-kraft-200 min-h-[190px] flex flex-col justify-center items-center text-center space-y-2">
              <p class="text-sm text-slate-600">
                Chưa có sticker nào được quét trong phiên này. Hãy hướng camera vào sticker hoặc bấm <strong>Quét thử nhận diện sticker</strong>!
              </p>
            </div>

            <div class="text-xs text-slate-600 bg-leaf-100/70 p-3.5 rounded-xl border border-leaf-500/20 leading-relaxed">
              <strong>Mẹo săn ưu đãi:</strong> Thu thập đủ <strong>6/6 sticker</strong> danh thắng &amp; sinh thái Côn Đảo để mở khóa mã voucher ưu đãi tại các quán cà phê, homestay và điểm dịch vụ liên kết.
            </div>
          </div>
        </div>
      </div>

      <!-- Bộ sưu tập 6 sticker minh họa từ ảnh mẫu -->
      <div class="space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <h3 class="font-display text-xl sm:text-2xl font-bold text-leaf-800">
            Bộ sưu tập 6 Sticker Côn Đảo
          </h3>
          <button
            type="button"
            onclick="unlockAllStickersDemo()"
            class="text-xs font-semibold text-leaf-800 underline hover:text-coral-600"
          >
            Mở khóa đủ bộ 6 sticker để xem thử voucher
          </button>
        </div>

        <div id="stickerCollectionGrid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5"></div>
      </div>
    </section>

  </main>

  <!-- Modal đọc bài báo chí đầy đủ -->
  <div
    id="articleModal"
    class="fixed inset-0 z-50 hidden bg-black/55 backdrop-blur-xs p-4 flex items-center justify-center"
    onclick="closeArticleModal(event)"
  >
    <div
      class="bg-[#FAF7F2] rounded-3xl max-w-2xl w-full max-h-[85vh] overflow-y-auto p-6 sm:p-8 border border-kraft-200 shadow-2xl space-y-4"
      onclick="event.stopPropagation()"
    >
      <div class="flex items-start justify-between gap-4 border-b border-kraft-200 pb-4">
        <div>
          <span id="modalArticleTag" class="inline-block px-2.5 py-0.5 rounded-full text-xs font-bold bg-coral-100 text-coral-600 mb-2"></span>
          <h3 id="modalArticleTitle" class="font-display text-xl sm:text-2xl font-extrabold text-leaf-800"></h3>
          <p id="modalArticleMeta" class="text-xs text-bark-600 mt-1"></p>
        </div>
        <button
          type="button"
          onclick="closeArticleModal()"
          class="p-2 rounded-xl bg-kraft-200 hover:bg-kraft-300 text-bark-700 font-bold text-sm shrink-0"
          aria-label="Đóng bài viết"
        >
          ✕
        </button>
      </div>
      <div id="modalArticleBody" class="space-y-3 text-sm sm:text-base text-slate-700 leading-relaxed"></div>
    </div>
  </div>

  <!-- Footer -->
  <footer class="bg-leaf-800 text-kraft-100 mt-14">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 grid grid-cols-1 md:grid-cols-3 gap-6 text-xs sm:text-sm">
      <div class="space-y-2">
        <div class="font-display font-extrabold text-base text-white">MỘC BÀNG: XÀ PHÒNG ĐẢO SỐ</div>
        <p class="text-kraft-100/85 leading-relaxed">
          Dự án khởi nghiệp học sinh Trường THPT Võ Thị Sáu - Côn Đảo. Kết hợp dược liệu lá bàng bản địa đã kiểm định chất lượng và trải nghiệm số Phygital.
        </p>
      </div>
      <div class="space-y-1.5">
        <div class="font-bold text-white">Liên hệ dự án</div>
        <p>Trưởng nhóm: Nguyễn Bùi Phúc Duyên (11D)</p>
        <p>SĐT: 0898503191 • GVHD: Đặng Thị Hiếu (0336315686)</p>
        <p>Email: nguyenbuiphucduyen0110@gmail.com</p>
      </div>
      <div class="space-y-1.5">
        <div class="font-bold text-white">Điều hướng nhanh</div>
        <div class="flex flex-wrap gap-x-4 gap-y-1.5">
          <button type="button" onclick="navigateTo('home')" class="hover:underline">Trang chủ</button>
          <button type="button" onclick="navigateTo('info')" class="hover:underline">Nguyên liệu</button>
          <button type="button" onclick="navigateTo('consult')" class="hover:underline">Tư vấn</button>
          <button type="button" onclick="navigateTo('journey')" class="hover:underline">Hành trình</button>
          <button type="button" onclick="navigateTo('press')" class="hover:underline">Báo chí</button>
          <button type="button" onclick="navigateTo('shop')" class="hover:underline">Mua hàng</button>
          <button type="button" onclick="navigateTo('souvenir')" class="hover:underline">Lưu niệm</button>
        </div>
      </div>
    </div>
    <div class="border-t border-white/15 py-3.5 text-center text-xs text-kraft-100/75 px-4">
      © 2026 Mộc Bàng - Xà Phòng Đảo Số • Trường THPT Võ Thị Sáu - Côn Đảo
    </div>
  </footer>

  <script>
    // =========================================================================
    // DỮ LIỆU DỰ ÁN (ĐỒNG BỘ VỚI BÁO CÁO & MẪU STICKER)
    // =========================================================================
    const STICKERS = [
      {
        id: 'bang-co-thu',
        code: 'MB-STK-01',
        name: 'Cây bàng cổ thụ ven biển',
        subtitle: 'Biểu tượng bóng mát & ký ức Côn Đảo',
        description: 'Tán bàng vươn dài trước sóng biển và bảng chỉ dẫn di sản, gợi nhắc sức sống bền bỉ của thiên nhiên và con người Côn Đảo.',
        voucherHint: 'Giảm 10% tại điểm cà phê & đồ uống đối tác',
        accent: '#2E5A44',
        svgArt: `
          <svg viewBox="0 0 160 120" class="w-32 h-24 mx-auto">
            <rect x="6" y="6" width="148" height="108" rx="22" fill="#FAF7F2" stroke="#E5DEC9" stroke-width="3"/>
            <path d="M16 92 Q45 84 80 90 T144 88" fill="none" stroke="#4A90A4" stroke-width="3" stroke-linecap="round"/>
            <path d="M58 88 Q62 66 54 52 M66 88 Q66 62 74 48 M72 88 Q74 68 86 58" stroke="#6E4E37" stroke-width="4.5" fill="none" stroke-linecap="round"/>
            <ellipse cx="66" cy="40" rx="34" ry="18" fill="#4A7C59"/>
            <ellipse cx="50" cy="34" rx="18" ry="11" fill="#2E5A44"/>
            <ellipse cx="82" cy="35" rx="17" ry="10" fill="#689A75"/>
            <circle cx="56" cy="32" r="2.5" fill="#D96B43"/>
            <circle cx="78" cy="30" r="2.5" fill="#D96B43"/>
            <rect x="102" y="68" width="22" height="14" rx="2" fill="#E6D5B8" stroke="#6E4E37" stroke-width="1.5"/>
            <line x1="113" y1="82" x2="113" y2="92" stroke="#6E4E37" stroke-width="2"/>
          </svg>
        `,
      },
      {
        id: 'canh-la-bang',
        code: 'MB-STK-02',
        name: 'Cành & quả bàng Côn Đảo',
        subtitle: 'Nguồn dược liệu tự nhiên giàu hoạt chất',
        description: 'Chùm lá bàng xanh mướt xen lá chuyển màu ấm áp cùng quả bàng đặc trưng — nguồn cảm hứng chiết xuất polyphenol, tannin và flavonoid.',
        voucherHint: 'Tặng kèm gói mẫu thử chăm sóc da xanh',
        accent: '#4A7C59',
        svgArt: `
          <svg viewBox="0 0 160 120" class="w-32 h-24 mx-auto">
            <rect x="14" y="6" width="132" height="108" rx="24" fill="#FAF7F2" stroke="#E5DEC9" stroke-width="3"/>
            <path d="M80 22 V62" stroke="#6E4E37" stroke-width="3" stroke-linecap="round"/>
            <ellipse cx="56" cy="36" rx="16" ry="8" transform="rotate(-25 56 36)" fill="#4A7C59"/>
            <ellipse cx="104" cy="36" rx="16" ry="8" transform="rotate(25 104 36)" fill="#4A7C59"/>
            <ellipse cx="52" cy="54" rx="16" ry="8" transform="rotate(-12 52 54)" fill="#2E5A44"/>
            <ellipse cx="108" cy="54" rx="16" ry="8" transform="rotate(15 108 54)" fill="#D96B43"/>
            <ellipse cx="80" cy="30" rx="11" ry="15" fill="#3C6E54"/>
            <path d="M74 62 Q70 78 72 88" stroke="#6E4E37" stroke-width="2" fill="none"/>
            <ellipse cx="72" cy="91" rx="6" ry="9" fill="#8A6448"/>
            <path d="M86 62 Q92 76 90 85" stroke="#6E4E37" stroke-width="2" fill="none"/>
            <ellipse cx="90" cy="88" rx="5.5" ry="8" fill="#6E4E37"/>
          </svg>
        `,
      },
      {
        id: 'vinh-ghenh-da',
        code: 'MB-STK-03',
        name: 'Vịnh & ghềnh đá biển xanh',
        subtitle: 'Sắc xanh ngọc bích của vịnh đảo',
        description: 'Gợi hình ảnh làn nước xanh trong vỗ nhẹ vào ghềnh đá và con thuyền nhỏ bình yên trên vịnh đảo Côn Đảo.',
        voucherHint: 'Ưu đãi thuê xe đạp / dạo biển đối tác',
        accent: '#2B7A8B',
        svgArt: `
          <svg viewBox="0 0 160 120" class="w-32 h-24 mx-auto">
            <rect x="8" y="8" width="144" height="104" rx="22" fill="#FAF7F2" stroke="#E5DEC9" stroke-width="3"/>
            <path d="M18 56 Q55 44 95 58 T142 54 V96 H18 Z" fill="#3BA4B8"/>
            <path d="M18 72 Q60 64 142 74 V96 H18 Z" fill="#237A8E"/>
            <path d="M18 46 Q42 26 64 52 L30 64 Z" fill="#C98A5B"/>
            <ellipse cx="116" cy="38" rx="18" ry="6" fill="#4A7C59"/>
            <path d="M96 72 H122 L117 80 H101 Z" fill="#D96B43"/>
          </svg>
        `,
      },
      {
        id: 'rua-bien-condao',
        code: 'MB-STK-04',
        name: 'Rùa biển Côn Đảo',
        subtitle: 'Biểu tượng bảo tồn sinh thái biển',
        description: 'Hình ảnh chú rùa biển thân thiện nhắc nhớ thông điệp du lịch có trách nhiệm, không xả rác nhựa để bảo vệ đại dương.',
        voucherHint: 'Giảm 15.000đ khi mua Combo Quà Tặng',
        accent: '#3C6E54',
        svgArt: `
          <svg viewBox="0 0 160 120" class="w-32 h-24 mx-auto">
            <rect x="12" y="8" width="136" height="104" rx="24" fill="#FAF7F2" stroke="#E5DEC9" stroke-width="3"/>
            <path d="M52 78 L42 94 L56 86 Z" fill="#4A7C59"/>
            <path d="M94 78 L106 92 L112 80 Z" fill="#4A7C59"/>
            <path d="M62 56 L46 44 L54 62 Z" fill="#4A7C59"/>
            <ellipse cx="76" cy="64" rx="28" ry="18" fill="#8A5A36" stroke="#533A28" stroke-width="2.5"/>
            <circle cx="112" cy="56" r="11" fill="#4A7C59"/>
            <circle cx="115" cy="54" r="2.2" fill="#1F2E26"/>
            <circle cx="112" cy="59" r="2.5" fill="#F29E85" fill-opacity="0.7"/>
          </svg>
        `,
      },
      {
        id: 'vach-da-song-vo',
        code: 'MB-STK-05',
        name: 'Vách đá sóng vỗ',
        subtitle: 'Vẻ đẹp hùng vĩ nơi đầu sóng ngọn gió',
        description: 'Vách đá nâu trầm sừng sững đón những con sóng bạc đầu — biểu tượng cho sự mạnh mẽ và cân bằng giữa đất trời.',
        voucherHint: 'Ưu đãi đồ uống giải khát tại điểm đối tác',
        accent: '#6E4E37',
        svgArt: `
          <svg viewBox="0 0 160 120" class="w-32 h-24 mx-auto">
            <rect x="10" y="8" width="140" height="104" rx="22" fill="#FAF7F2" stroke="#E5DEC9" stroke-width="3"/>
            <path d="M20 26 L56 26 L68 58 L48 92 H20 Z" fill="#9E6238"/>
            <path d="M48 92 Q74 68 102 82 T140 78 V96 H48 Z" fill="#2B7A8B"/>
            <path d="M62 76 Q76 62 90 74 Q102 64 116 76" fill="none" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round"/>
          </svg>
        `,
      },
      {
        id: 'trekking-kham-pha',
        code: 'MB-STK-06',
        name: 'Trekking rừng núi & biển đảo',
        subtitle: 'Hành trình trải nghiệm thiên nhiên & cân bằng số',
        description: 'Bước chân du khách tự túc mang ba lô khám phá cung đường nối rừng xanh và biển biếc, tạm rời màn hình để sống chậm lại.',
        voucherHint: 'Mở khóa trọn bộ voucher đặc quyền Mộc Bàng',
        accent: '#D96B43',
        svgArt: `
          <svg viewBox="0 0 160 120" class="w-32 h-24 mx-auto">
            <rect x="12" y="8" width="136" height="104" rx="22" fill="#FAF7F2" stroke="#E5DEC9" stroke-width="3"/>
            <polygon points="88,88 118,40 144,88" fill="#5D736F"/>
            <polygon points="72,88 96,50 120,88" fill="#4A7C59"/>
            <path d="M22 68 Q55 62 84 74 V92 H22 Z" fill="#3BA4B8"/>
            <path d="M56 92 Q78 78 112 92 Z" fill="#E6C29F"/>
            <circle cx="64" cy="54" r="4.5" fill="#6E4E37"/>
            <path d="M64 59 V74 M64 64 L57 70 M64 64 L71 69 M64 74 L58 86 M64 74 L70 86" stroke="#2E5A44" stroke-width="2.5" stroke-linecap="round"/>
            <rect x="57" y="59" width="6" height="10" rx="1.5" fill="#D96B43"/>
          </svg>
        `,
      },
    ];

    const PRODUCTS = [
      {
        id: 'soap-moc-bang',
        name: 'Xà Phòng Mộc Bàng Lá Bàng Côn Đảo',
        price: 110000,
        badge: 'Sản phẩm cốt lõi',
        desc: 'Bánh xà phòng thiên nhiên chiết xuất dịch chiết lá bàng Côn Đảo (polyphenol, tannin, flavonoid), đã kiểm định tại ĐH Trà Vinh, kèm bao bì giấy di sản & 1 sticker ngẫu nhiên.',
        color: 'from-leaf-100 to-kraft-100',
      },
      {
        id: 'giftset-di-san',
        name: 'Combo Quà Tặng Di Sản Mộc Bàng (Giftset 3 Bánh)',
        price: 300000,
        badge: 'Quà tặng ý nghĩa',
        desc: 'Bộ 3 bánh xà phòng Mộc Bàng đóng hộp giấy di sản cao cấp kèm bộ sưu tập sticker danh thắng Côn Đảo — lý tưởng làm quà tặng hoặc tri ân.',
        color: 'from-coral-100 to-kraft-100',
      },
      {
        id: 'combo-kham-pha-2',
        name: 'Bộ Đôi Du Lịch Xanh Mộc Bàng (2 Bánh)',
        price: 205000,
        badge: 'Tiết kiệm',
        desc: 'Gồm 2 bánh xà phòng lá bàng gọn nhẹ cho chuyến du lịch tự túc Côn Đảo, tăng cơ hội sưu tầm sticker và nhận mã QR ưu đãi.',
        color: 'from-leaf-100 via-kraft-50 to-coral-100/60',
      },
    ];

    const PLACES = [
      {
        name: 'Vườn Quốc gia Côn Đảo',
        category: 'sight',
        categoryLabel: 'Tham quan',
        desc: 'Hệ sinh thái rừng nhiệt đới hải đảo phong phú, cung đường đi bộ dưới tán cây xanh mát giúp thư giãn và cân bằng số.',
        tip: 'Nên đi buổi sáng sớm, mang nước cá nhân và giữ gìn vệ sinh rừng.',
      },
      {
        name: 'Hòn Bảy Cạnh',
        category: 'sight',
        categoryLabel: 'Tham quan',
        desc: 'Hòn đảo nổi bật với rừng ngập mặn ven biển và giá trị bảo tồn sinh thái biển đặc trưng của Côn Đảo.',
        tip: 'Kiểm tra lịch tàu/cano và thời tiết biển trước khi khởi hành.',
      },
      {
        name: 'Mũi Cá Mập',
        category: 'sight',
        categoryLabel: 'Tham quan',
        desc: 'Mũi đá vươn ra biển với tầm nhìn thoáng đãng và vách đá tự nhiên ấn tượng cho những bức ảnh kỷ niệm.',
        tip: 'Chú ý an toàn khi di chuyển trên ghềnh đá và tránh đứng sát mép sóng lớn.',
      },
      {
        name: 'Quán Cà Phê & Góc Chậm Côn Đảo',
        category: 'food',
        categoryLabel: 'Quán ăn & Cà phê',
        desc: 'Không gian yên tĩnh dưới bóng cây xanh, phù hợp nghỉ chân buổi trưa, đọc sách hoặc lên kế hoạch lộ trình tự túc.',
        tip: 'Thời điểm lý tưởng để nghỉ ngơi giữa ngày và sạc pin thiết bị.',
      },
      {
        name: 'Quán Ăn Hải Sản & Cơm Đảo Địa Phương',
        category: 'food',
        categoryLabel: 'Quán ăn & Cà phê',
        desc: 'Gợi ý bữa ăn đậm vị biển đảo với hải sản tươi, canh chua cá biển và rau xanh địa phương.',
        tip: 'Hỏi rõ giá món theo thời giá trước khi gọi món.',
      },
      {
        name: 'Điểm Liên Kết Voucher Mộc Bàng (Homestay / Quầy Lưu Niệm)',
        category: 'voucher',
        categoryLabel: 'Điểm đổi voucher',
        desc: 'Các điểm lưu trú, quán nước và điểm dịch vụ đồng hành cùng dự án để du khách đổi ưu đãi khi sưu tầm sticker.',
        tip: 'Mở tab Lưu niệm để kiểm tra bộ sticker và mã ưu đãi của bạn.',
      },
    ];

    const PRESS_ARTICLES = [
      {
        id: 'article-1',
        tag: 'Ký ức lịch sử',
        title: 'Cây bàng Côn Đảo và những trang sử kiên cường của người tù cách mạng',
        meta: 'Chuyên mục Báo chí & Di sản • Ban biên tập Mộc Bàng',
        summary: 'Từ những năm tháng lao lý khắc nghiệt, cây bàng ở Côn Đảo đã trở thành biểu tượng của ý chí sống, tình đồng chí và niềm tin bất khuất của những người tù Côn Đảo.',
        paragraphs: [
          'Nhắc đến Côn Đảo, bên cạnh màu xanh của biển cả và núi rừng, nhiều người lập tức nhớ đến hình ảnh cây bàng — loài cây gắn bó mật thiết với không gian lịch sử nơi đây.',
          'Trong ký ức lịch sử Côn Đảo, những tán bàng xanh giữa sân trại tù không chỉ gợi lên hình ảnh quê hương thanh bình mà còn gắn với tinh thần tương trợ, sẻ chia và ý chí kiên cường vượt qua gian khổ của những người tù cách mạng.',
          'Ngày nay, khi đặt chân đến Côn Đảo, du khách không chỉ tham quan di tích mà còn lắng nghe câu chuyện phía sau từng tán lá để trân trọng hơn giá trị của hòa bình và đời sống hiện tại.',
        ],
      },
      {
        id: 'article-2',
        tag: 'Sinh thái & Sáng tạo',
        title: 'Từ tán lá bàng bản địa đến bánh xà phòng xanh mang tinh thần "Đảo Số"',
        meta: 'Khoa học & Khởi nghiệp học sinh • THPT Võ Thị Sáu - Côn Đảo',
        summary: 'Nhóm học sinh Côn Đảo tìm hướng đi mới từ nguồn lá bàng sẵn có, kết hợp kiểm định chất lượng an toàn và trải nghiệm số Phygital dành cho du khách tự túc.',
        paragraphs: [
          'Nếu hạt bàng rang đã quen thuộc với du khách gần xa, nhóm học sinh Trường THPT Võ Thị Sáu - Côn Đảo đặt câu hỏi: làm thế nào để lá bàng bản địa tiếp tục kể câu chuyện mới theo hướng xanh và bền vững?',
          'Qua quá trình tìm hiểu đặc tính sinh học của Terminalia catappa (giàu polyphenol, tannin, flavonoid) và kiểm nghiệm mẫu tại Trung tâm Phân tích và Kiểm nghiệm Đại học Trà Vinh, sản phẩm xà phòng Mộc Bàng ra đời với tiêu chí an toàn, bao bì giấy thân thiện môi trường và không dùng nhựa.',
          'Điểm đặc biệt của dự án là kết nối vật lý và số: mỗi hộp sản phẩm mở ra câu chuyện di sản, bộ sticker danh thắng và công cụ hỗ trợ du khách khám phá Côn Đảo tự túc có trách nhiệm.',
        ],
      },
      {
        id: 'article-3',
        tag: 'Cân bằng số',
        title: 'Rời màn hình giữa thiên nhiên Côn Đảo: Trải nghiệm chạm vào đảo xanh',
        meta: 'Góc nhìn du lịch xanh • Dự án Mộc Bàng',
        summary: 'Sử dụng công nghệ vừa đủ để dẫn đường và lưu giữ kỷ niệm, rồi dành nhiều thời gian hơn cho gió biển, rừng cây và những cuộc trò chuyện thật.',
        paragraphs: [
          'Du khách trẻ ngày nay đi du lịch tự túc thường mang theo điện thoại cho mọi thao tác: tra cứu bản đồ, đặt xe, chụp ảnh và cập nhật mạng xã hội. Công nghệ giúp chuyến đi thuận tiện nhưng đôi khi khiến ta lướt qua khoảnh khắc hiện tại.',
          'Mô hình trải nghiệm gắn với thiên nhiên Côn Đảo hướng tới "cân bằng số": dùng mã QR, lộ trình gợi ý và bộ sticker sưu tầm như một trò chơi nhẹ nhàng, sau đó khuyến khích người trải nghiệm ngẩng nhìn bầu trời, lắng nghe sóng vỗ và sống chậm lại.',
          'Mỗi chiếc sticker cầm tay hay bánh xà phòng hương thảo mộc tự nhiên chính là lời nhắc nhỏ để bạn mang theo một phần bình yên của Côn Đảo về nhà.',
        ],
      },
    ];

    // =========================================================================
    // TRẠNG THÁI ỨNG DỤNG
    // =========================================================================
    let currentView = 'home';
    let currentPlaceFilter = 'all';
    let cart = [{ id: 'soap-moc-bang', qty: 1 }];
    let collectedStickers = new Set(['bang-co-thu']);
    let cameraStream = null;
    let facingMode = 'environment';

    // =========================================================================
    // ĐIỀU HƯỚNG & GIAO DIỆN CHUNG
    // =========================================================================
    function navigateTo(viewName) {
      currentView = viewName;
      document.querySelectorAll('.page-view').forEach((sec) => {
        sec.classList.toggle('hidden', sec.id !== `view-${viewName}`);
      });

      document.querySelectorAll('.nav-btn').forEach((btn) => {
        const active = btn.dataset.nav === viewName;
        btn.classList.toggle('bg-leaf-800', active);
        btn.classList.toggle('text-white', active);
        btn.classList.toggle('text-leaf-800', !active);
        btn.classList.toggle('hover:bg-leaf-100', !active);
      });

      if (viewName !== 'souvenir') {
        stopStickerCamera();
      }

      window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    function toggleMobileMenu() {
      const panel = document.getElementById('mobileMenuPanel');
      const openIcon = document.getElementById('menuIconOpen');
      const closeIcon = document.getElementById('menuIconClose');
      const willOpen = panel.classList.contains('hidden');
      panel.classList.toggle('hidden', !willOpen);
      openIcon.classList.toggle('hidden', willOpen);
      closeIcon.classList.toggle('hidden', !willOpen);
    }

    function closeMobileMenu() {
      document.getElementById('mobileMenuPanel').classList.add('hidden');
      document.getElementById('menuIconOpen').classList.remove('hidden');
      document.getElementById('menuIconClose').classList.add('hidden');
    }

    function showToast(message, type = 'info') {
      const container = document.getElementById('toastContainer');
      const toast = document.createElement('div');
      const styleMap = {
        info: 'bg-leaf-800 text-kraft-50 border-leaf-600',
        success: 'bg-emerald-800 text-white border-emerald-600',
        warn: 'bg-coral-600 text-white border-coral-500',
      };
      toast.className = `pointer-events-auto rounded-2xl px-4 py-3 text-xs sm:text-sm font-medium shadow-xl border ${styleMap[type] || styleMap.info} transition-all duration-300`;
      toast.textContent = message;
      container.appendChild(toast);

      setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(8px)';
        setTimeout(() => toast.remove(), 300);
      }, 3200);
    }

    function formatVND(amount) {
      return new Intl.NumberFormat('vi-VN').format(amount) + 'đ';
    }

    // =========================================================================
    // 3. CHATBOX TƯ VẤN
    // =========================================================================
    function initChat() {
      const box = document.getElementById('chatMessages');
      box.innerHTML = '';
      appendChatMessage(
        'bot',
        'Xin chào! Mình là Trợ lý Mộc Bàng AI của nhóm học sinh Trường THPT Võ Thị Sáu - Côn Đảo. Bạn muốn tìm hiểu về thành phần lá bàng, kiểm định chất lượng, giá sản phẩm, sưu tầm sticker hay lịch trình du lịch Côn Đảo?'
      );
    }

    function appendChatMessage(sender, text) {
      const box = document.getElementById('chatMessages');
      const wrap = document.createElement('div');
      wrap.className = `flex ${sender === 'user' ? 'justify-end' : 'justify-start'}`;

      const bubble = document.createElement('div');
      bubble.className =
        sender === 'user'
          ? 'max-w-[82%] rounded-2xl rounded-br-sm bg-leaf-800 text-white px-4 py-2.5 text-xs sm:text-sm leading-relaxed shadow-sm'
          : 'max-w-[85%] rounded-2xl rounded-bl-sm bg-[#FAF7F2] text-slate-800 border border-kraft-200 px-4 py-2.5 text-xs sm:text-sm leading-relaxed shadow-sm';
      bubble.textContent = text;
      wrap.appendChild(bubble);
      box.appendChild(wrap);
      box.scrollTop = box.scrollHeight;
    }

    function generateBotReply(query) {
      const q = query.toLowerCase();
      if (q.includes('kiểm định') || q.includes('thành phần') || q.includes('lá bàng') || q.includes('pH')) {
        return 'Xà phòng Mộc Bàng chiết xuất từ lá bàng Côn Đảo (Terminalia catappa) giàu polyphenol, tannin và flavonoid, hỗ trợ kháng khuẩn nhẹ, chống oxy hóa và làm dịu da. Sản phẩm đã được kiểm nghiệm đạt chuẩn an toàn tại Trung tâm Phân tích và Kiểm nghiệm Đại học Trà Vinh (vi sinh, kim loại nặng, độ pH, độ an toàn trên da).';
      }
      if (q.includes('giá') || q.includes('mua') || q.includes('dùng') || q.includes('ship')) {
        return 'Xà phòng Mộc Bàng có giá bán lẻ 110.000đ/bánh (khung khảo sát 90.000đ - 120.000đ), cùng các gói combo quà tặng trên trang Mua hàng. Khi dùng, bạn tạo bọt nhẹ với nước, massage lên da và xả sạch; bảo quản nơi khô ráo, tránh đọng nước.';
      }
      if (q.includes('sticker') || q.includes('voucher') || q.includes('camera') || q.includes('qr')) {
        return 'Mỗi sản phẩm đi kèm sticker danh thắng Côn Đảo và mã QR. Bạn có thể vào trang Lưu niệm để bật camera nhận diện sticker hoặc quét thử mẫu, thu thập đủ 6/6 sticker để đổi voucher ưu đãi tại các điểm liên kết trên đảo.';
      }
      if (q.includes('lịch trình') || q.includes('tour') || q.includes('ăn') || q.includes('đi đâu')) {
        return 'Bạn có thể sang trang Hành trình để xem gợi ý tour tự túc 1 ngày, 2 ngày 1 đêm, 3 ngày 2 đêm, lọc địa điểm tham quan/quán ăn/điểm đổi voucher và tự sinh lộ trình cá nhân hóa theo số ngày, sở thích và ngân sách!';
      }
      if (q.includes('liên hệ') || q.includes('trưởng nhóm') || q.includes('duyên') || q.includes('hiếu')) {
        return 'Đại diện dự án là bạn Nguyễn Bùi Phúc Duyên (Lớp 11D, Trường THPT Võ Thị Sáu - Côn Đảo, SĐT: 0898503191, Email: nguyenbuiphucduyen0110@gmail.com) và giáo viên hướng dẫn Đặng Thị Hiếu (SĐT: 0336315686).';
      }
      return 'Cảm ơn câu hỏi của bạn! Dự án Mộc Bàng kết hợp xà phòng thiên nhiên từ lá bàng Côn Đảo đã kiểm định chất lượng với bao bì giấy di sản, bộ 6 sticker danh thắng và nền tảng hỗ trợ du lịch tự túc. Bạn có thể chọn các nút gợi ý nhanh phía trên để xem chi tiết nhé.';
    }

    function handleChatSubmit(e) {
      e.preventDefault();
      const input = document.getElementById('chatInput');
      const text = input.value.trim();
      if (!text) return;
      appendChatMessage('user', text);
      input.value = '';
      setTimeout(() => {
        appendChatMessage('bot', generateBotReply(text));
      }, 250);
    }

    function sendQuickPrompt(promptText) {
      appendChatMessage('user', promptText);
      setTimeout(() => {
        appendChatMessage('bot', generateBotReply(promptText));
      }, 220);
    }

    // =========================================================================
    // 4. HÀNH TRÌNH & TẠO LỘ TRÌNH CÁ NHÂN HÓA
    // =========================================================================
    function renderPlaces() {
      const grid = document.getElementById('placesGrid');
      const filtered = currentPlaceFilter === 'all' ? PLACES : PLACES.filter((p) => p.category === currentPlaceFilter);

      document.querySelectorAll('.place-filter-btn').forEach((btn) => {
        const active = btn.dataset.placeFilter === currentPlaceFilter;
        btn.className = active
          ? 'place-filter-btn px-3.5 py-1.5 rounded-full text-xs font-bold bg-leaf-800 text-white transition'
          : 'place-filter-btn px-3.5 py-1.5 rounded-full text-xs font-bold bg-kraft-100 hover:bg-kraft-200 text-bark-700 transition';
      });

      grid.innerHTML = filtered
        .map(
          (place) => `
          <div class="rounded-2xl bg-kraft-50 p-4 border border-kraft-200 flex flex-col justify-between space-y-3">
            <div>
              <span class="inline-block px-2.5 py-0.5 rounded-full text-[11px] font-bold ${
                place.category === 'voucher'
                  ? 'bg-coral-100 text-coral-600'
                  : place.category === 'food'
                  ? 'bg-amber-100 text-bark-700'
                  : 'bg-leaf-100 text-leaf-800'
              }">${place.categoryLabel}</span>
              <h4 class="font-display font-bold text-base text-leaf-800 mt-2">${place.name}</h4>
              <p class="text-xs sm:text-sm text-slate-600 mt-1 leading-relaxed">${place.desc}</p>
            </div>
            <div class="text-xs text-bark-600 bg-white/80 rounded-xl p-2.5 border border-kraft-200">
              💡 <strong>Gợi ý:</strong> ${place.tip}
            </div>
          </div>
        `
        )
        .join('');
    }

    function filterPlaces(category) {
      currentPlaceFilter = category;
      renderPlaces();
    }

    function applyTourPreset(days, interest) {
      document.getElementById('tripDays').value = String(days);
      document.getElementById('tripInterest').value = interest;
      buildItineraryOutput(days, interest, document.getElementById('tripBudget').value);
      document.getElementById('itineraryForm').scrollIntoView({ behavior: 'smooth', block: 'center' });
      showToast(`Đã cập nhật preset ${days} ngày • ${interest}`, 'info');
    }

    function generateCustomItinerary(e) {
      e.preventDefault();
      const days = parseInt(document.getElementById('tripDays').value, 10);
      const interest = document.getElementById('tripInterest').value;
      const budget = document.getElementById('tripBudget').value;
      buildItineraryOutput(days, interest, budget);
      showToast('Đã tạo lộ trình cá nhân hóa cho chuyến đi Côn Đảo!', 'success');
    }

    function buildItineraryOutput(days, interest, budget) {
      const container = document.getElementById('generatedItinerary');
      const morningByInterest = {
        'Biển đảo & thiên nhiên': 'Dạo biển sớm, ngắm làn nước xanh vịnh đảo và khám phá tuyến rừng / ghềnh đá tự nhiên.',
        'Di tích & văn hóa': 'Tham quan không gian di tích lịch sử, tìm hiểu câu chuyện cây bàng Côn Đảo và bản sắc đảo.',
        'Ẩm thực địa phương': 'Thưởng thức bữa sáng đậm chất đảo, ghé chợ địa phương và trải nghiệm quán cà phê ven đường.',
        'Thư giãn & cân bằng số': 'Đi bộ chậm dưới tán cây xanh, hít thở gió biển và đặt chế độ hạn chế thông báo điện thoại.',
      };
      const afternoonByInterest = {
        'Biển đảo & thiên nhiên': 'Khám phá Vườn Quốc gia Côn Đảo / Hòn Bảy Cạnh hoặc cung đường trekking nhẹ nhàng.',
        'Di tích & văn hóa': 'Ghé các điểm văn hóa – lịch sử và tìm hiểu bao bì kể chuyện di sản của xà phòng Mộc Bàng.',
        'Ẩm thực địa phương': 'Thưởng thức bữa trưa hải sản địa phương và nghỉ ngơi tại quán cà phê bóng mát.',
        'Thư giãn & cân bằng số': 'Thư giãn tắm rửa với xà phòng lá bàng tự nhiên, viết nhật ký giấy và nghỉ ngơi phục hồi năng lượng.',
      };

      let html = `
        <div class="rounded-2xl bg-white p-4 border border-kraft-200 flex flex-wrap items-center justify-between gap-2 text-xs sm:text-sm">
          <div><strong class="text-leaf-800">Lộ trình đề xuất:</strong> ${days} ngày • <strong class="text-coral-600">${interest}</strong></div>
          <div class="text-bark-600 font-medium">Ngân sách: ${budget}</div>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-${days === 1 ? '1' : days === 2 ? '2' : '3'} gap-4">
      `;

      for (let d = 1; d <= days; d++) {
        html += `
          <div class="rounded-2xl bg-white p-5 border border-kraft-200 shadow-card space-y-3">
            <div class="inline-block px-3 py-1 rounded-full text-xs font-bold bg-leaf-800 text-white">Ngày ${d}</div>
            <div class="space-y-2 text-xs sm:text-sm text-slate-700">
              <div><strong class="text-leaf-800">• Buổi sáng:</strong> ${morningByInterest[interest]}</div>
              <div><strong class="text-coral-600">• Buổi chiều:</strong> ${afternoonByInterest[interest]}</div>
              <div><strong class="text-bark-700">• Buổi tối:</strong> Dùng bữa tối địa phương, quét/sưu tầm sticker tại điểm liên kết và nghỉ ngơi sớm.</div>
            </div>
          </div>
        `;
      }

      html += '</div>';
      container.innerHTML = html;
    }

    // =========================================================================
    // 5. TRANG BÁO CHÍ
    // =========================================================================
    function renderPressArticles() {
      const grid = document.getElementById('pressGrid');
      grid.innerHTML = PRESS_ARTICLES.map(
        (art) => `
          <article class="rounded-3xl bg-[#FAF7F2] p-6 border border-kraft-200 shadow-card flex flex-col justify-between space-y-4">
            <div class="space-y-2.5">
              <span class="inline-block px-3 py-1 rounded-full text-xs font-bold bg-coral-100 text-coral-600">${art.tag}</span>
              <h3 class="font-display font-bold text-lg sm:text-xl text-leaf-800 leading-snug">${art.title}</h3>
              <p class="text-xs text-bark-600 font-medium">${art.meta}</p>
              <p class="text-sm text-slate-600 leading-relaxed">${art.summary}</p>
            </div>
            <button
              type="button"
              onclick="openArticleModal('${art.id}')"
              class="self-start px-4 py-2 rounded-xl bg-leaf-100 hover:bg-leaf-800 hover:text-white text-leaf-800 font-bold text-xs sm:text-sm transition"
            >
              Đọc bài đầy đủ →
            </button>
          </article>
        `
      ).join('');
    }

    function openArticleModal(articleId) {
      const art = PRESS_ARTICLES.find((a) => a.id === articleId);
      if (!art) return;
      document.getElementById('modalArticleTag').textContent = art.tag;
      document.getElementById('modalArticleTitle').textContent = art.title;
      document.getElementById('modalArticleMeta').textContent = art.meta;
      document.getElementById('modalArticleBody').innerHTML = art.paragraphs.map((p) => `<p>${p}</p>`).join('');
      document.getElementById('articleModal').classList.remove('hidden');
    }

    function closeArticleModal(event) {
      if (!event || event.target.id === 'articleModal') {
        document.getElementById('articleModal').classList.add('hidden');
      }
    }

    // =========================================================================
    // 6. TRANG MUA HÀNG & GIỎ HÀNG
    // =========================================================================
    function renderProducts() {
      const grid = document.getElementById('productsGrid');
      grid.innerHTML = PRODUCTS.map(
        (prod) => `
          <div class="rounded-3xl bg-[#FAF7F2] p-5 border border-kraft-200 shadow-card flex flex-col justify-between space-y-4">
            <div class="space-y-3">
              <div class="rounded-2xl bg-gradient-to-br ${prod.color} h-36 flex flex-col items-center justify-center p-4 border border-kraft-200 text-center">
                <span class="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-white/90 text-leaf-800 mb-2">${prod.badge}</span>
                <div class="font-display font-extrabold text-xl text-leaf-800">${formatVND(prod.price)}</div>
              </div>
              <h3 class="font-display font-bold text-base sm:text-lg text-leaf-800 leading-snug">${prod.name}</h3>
              <p class="text-xs sm:text-sm text-slate-600 leading-relaxed">${prod.desc}</p>
            </div>
            <button
              type="button"
              onclick="addToCart('${prod.id}')"
              class="w-full py-2.5 px-4 rounded-xl bg-leaf-800 hover:bg-leaf-700 text-white font-bold text-xs sm:text-sm transition"
            >
              + Thêm vào giỏ hàng
            </button>
          </div>
        `
      ).join('');
    }

    function addToCart(productId) {
      const found = cart.find((item) => item.id === productId);
      if (found) {
        found.qty += 1;
      } else {
        cart.push({ id: productId, qty: 1 });
      }
      updateCartSummary();
      const prod = PRODUCTS.find((p) => p.id === productId);
      showToast(`Đã thêm "${prod.name}" vào giỏ hàng`, 'success');
    }

    function changeCartQty(productId, delta) {
      const item = cart.find((i) => i.id === productId);
      if (!item) return;
      item.qty += delta;
      if (item.qty <= 0) {
        cart = cart.filter((i) => i.id !== productId);
      }
      updateCartSummary();
    }

    function updateCartSummary() {
      const totalQty = cart.reduce((sum, i) => sum + i.qty, 0);
      document.getElementById('headerCartBadge').textContent = totalQty;
      document.getElementById('mobileCartBadge').textContent = totalQty;
      document.getElementById('cartItemCountLabel').textContent = `${totalQty} sản phẩm`;

      const listEl = document.getElementById('cartItemsList');
      if (cart.length === 0) {
        listEl.innerHTML = '<p class="text-sm text-slate-500 py-5 text-center">Giỏ hàng đang trống.</p>';
      } else {
        listEl.innerHTML = cart
          .map((item) => {
            const prod = PRODUCTS.find((p) => p.id === item.id);
            const lineTotal = prod.price * item.qty;
            return `
              <div class="rounded-2xl bg-white p-3 border border-kraft-200 flex items-center justify-between gap-2">
                <div class="min-w-0">
                  <div class="font-bold text-xs sm:text-sm text-leaf-800 truncate">${prod.name}</div>
                  <div class="text-xs text-bark-600">${formatVND(lineTotal)}</div>
                </div>
                <div class="flex items-center gap-1.5 shrink-0">
                  <button type="button" onclick="changeCartQty('${prod.id}', -1)" class="w-7 h-7 rounded-lg bg-kraft-200 hover:bg-kraft-300 font-bold text-sm">-</button>
                  <span class="w-6 text-center text-xs sm:text-sm font-bold">${item.qty}</span>
                  <button type="button" onclick="changeCartQty('${prod.id}', 1)" class="w-7 h-7 rounded-lg bg-leaf-800 hover:bg-leaf-700 text-white font-bold text-sm">+</button>
                </div>
              </div>
            `;
          })
          .join('');
      }

      const subtotal = cart.reduce((sum, item) => {
        const prod = PRODUCTS.find((p) => p.id === item.id);
        return sum + prod.price * item.qty;
      }, 0);

      const area = document.getElementById('buyerArea') ? document.getElementById('buyerArea').value : 'condao';
      const shipping = subtotal === 0 ? 0 : area === 'condao' ? 15000 : 30000;
      const grandTotal = subtotal + shipping;

      document.getElementById('cartSubtotal').textContent = formatVND(subtotal);
      document.getElementById('cartShipping').textContent = formatVND(shipping);
      document.getElementById('cartTotal').textContent = formatVND(grandTotal);
    }

    async function submitOrder(e) {
      e.preventDefault();
      if (cart.length === 0) {
        showToast('Vui lòng chọn ít nhất 1 sản phẩm trước khi đặt hàng!', 'warn');
        return;
      }

      const payload = {
        customer_name: document.getElementById('buyerName').value.trim(),
        phone: document.getElementById('buyerPhone').value.trim(),
        area: document.getElementById('buyerArea').value,
        address: document.getElementById('buyerAddress').value.trim(),
        payment_method: document.getElementById('paymentMethod').value,
        items: cart.map((item) => {
          const prod = PRODUCTS.find((p) => p.id === item.id);
          return { id: prod.id, name: prod.name, price: prod.price, qty: item.qty };
        }),
      };

      try {
        const res = await fetch('/api/orders', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok || !data.ok) {
          throw new Error(data.message || 'Không thể tạo đơn hàng');
        }

        const box = document.getElementById('orderConfirmationBox');
        box.classList.remove('hidden');
        box.innerHTML = `
          <div class="font-bold text-base">✓ Đặt hàng thành công — Mã đơn: <span class="underline">${data.order.order_code}</span></div>
          <div>Người nhận: <strong>${data.order.customer_name}</strong> (${data.order.phone})</div>
          <div>Địa chỉ: ${data.order.address}</div>
          <div>Thanh toán: <strong>${data.order.payment_method}</strong> • Tổng tiền: <strong>${formatVND(data.order.total)}</strong></div>
        `;

        cart = [];
        updateCartSummary();
        document.getElementById('checkoutForm').reset();
        showToast(`Đặt hàng thành công! Mã đơn ${data.order.order_code}`, 'success');
      } catch (err) {
        showToast(err.message || 'Có lỗi khi gửi đơn hàng', 'warn');
      }
    }

    // =========================================================================
    // 7. TRANG LƯU NIỆM: BỘ STICKER & CAMERA NHẬN DIỆN
    // =========================================================================
    function renderStickersCollection() {
      const grid = document.getElementById('stickerCollectionGrid');
      const count = collectedStickers.size;
      document.getElementById('stickerProgressText').textContent = `${count} / ${STICKERS.length} Sticker`;
      document.getElementById('headerStickerBadge').textContent = `${count}/${STICKERS.length}`;

      const claimBtn = document.getElementById('claimVoucherBtn');
      if (count >= STICKERS.length) {
        claimBtn.disabled = false;
        claimBtn.className = 'px-4 py-2 rounded-xl bg-coral-500 hover:bg-coral-600 text-white font-bold text-xs sm:text-sm shadow transition cursor-pointer';
      } else {
        claimBtn.disabled = true;
        claimBtn.className = 'px-4 py-2 rounded-xl bg-kraft-200 text-bark-700 font-bold text-xs sm:text-sm transition cursor-not-allowed';
      }

      grid.innerHTML = STICKERS.map((stk) => {
        const owned = collectedStickers.has(stk.id);
        return `
          <div class="rounded-3xl bg-[#FAF7F2] p-5 border ${owned ? 'border-leaf-600 shadow-soft' : 'border-kraft-200 opacity-85'} flex flex-col justify-between space-y-4">
            <div class="space-y-3">
              <div class="flex items-center justify-between">
                <span class="text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-kraft-200 text-bark-700">${stk.code}</span>
                <span class="text-[11px] font-bold px-2.5 py-0.5 rounded-full ${
                  owned ? 'bg-leaf-100 text-leaf-800' : 'bg-slate-200 text-slate-600'
                }">${owned ? '✓ Đã thu thập' : 'Chưa thu thập'}</span>
              </div>

              <div class="sticker-diecut py-1">
                ${stk.svgArt}
              </div>

              <div>
                <h4 class="font-display font-bold text-base text-leaf-800">${stk.name}</h4>
                <p class="text-xs font-semibold text-coral-600">${stk.subtitle}</p>
                <p class="text-xs sm:text-sm text-slate-600 mt-1.5 leading-relaxed">${stk.description}</p>
              </div>
            </div>

            <div class="pt-2 border-t border-kraft-200 flex items-center justify-between gap-2">
              <span class="text-[11px] text-bark-600">🎁 ${stk.voucherHint}</span>
              <button
                type="button"
                onclick="markStickerCollected('${stk.id}', 'Thủ công')"
                class="px-3 py-1.5 rounded-xl text-xs font-bold ${
                  owned ? 'bg-leaf-100 text-leaf-800' : 'bg-leaf-800 hover:bg-leaf-700 text-white'
                } shrink-0 transition"
              >
                ${owned ? 'Đã lưu' : 'Nhận sticker'}
              </button>
            </div>
          </div>
        `;
      }).join('');
    }

    function markStickerCollected(stickerId, sourceLabel = 'Camera') {
      const stk = STICKERS.find((s) => s.id === stickerId);
      if (!stk) return;
      const isNew = !collectedStickers.has(stickerId);
      collectedStickers.add(stickerId);
      renderStickersCollection();

      document.getElementById('recognitionResultCard').innerHTML = `
        <div class="sticker-diecut">${stk.svgArt}</div>
        <div class="font-display font-bold text-base text-leaf-800">${stk.name}</div>
        <div class="text-xs text-coral-600 font-semibold">Độ khớp mẫu: 96,8% • Nguồn: ${sourceLabel}</div>
        <div class="text-xs text-slate-600 mt-1">Ưu đãi gắn kèm: ${stk.voucherHint}</div>
      `;

      if (isNew) {
        showToast(`Đã nhận diện & sưu tầm sticker "${stk.name}"!`, 'success');
      } else {
        showToast(`Đã nhận diện lại sticker "${stk.name}"`, 'info');
      }
    }

    function simulateStickerScan() {
      // Ưu tiên quét sticker chưa có trước để người dùng dễ sưu tầm đủ bộ
      const uncollected = STICKERS.filter((s) => !collectedStickers.has(s.id));
      const pool = uncollected.length > 0 ? uncollected : STICKERS;
      const picked = pool[Math.floor(Math.random() * pool.length)];
      markStickerCollected(picked.id, 'Quét thử nhận diện');
    }

    function unlockAllStickersDemo() {
      STICKERS.forEach((s) => collectedStickers.add(s.id));
      renderStickersCollection();
      showToast('Đã mở khóa trọn bộ 6/6 sticker Côn Đảo! Bạn có thể bấm Đổi Voucher.', 'success');
    }

    function claimVoucherReward() {
      if (collectedStickers.size < STICKERS.length) {
        showToast('Hãy thu thập đủ 6/6 sticker để đổi voucher nhé!', 'warn');
        return;
      }
      showToast('Mã voucher của bạn: MOCBANG-CONDAO15 — Giảm 15% tại các điểm dịch vụ liên kết!', 'success');
    }

    async function startStickerCamera() {
      const video = document.getElementById('cameraVideo');
      const placeholder = document.getElementById('cameraPlaceholder');
      const badge = document.getElementById('cameraStatusBadge');

      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        badge.textContent = 'Trình duyệt không hỗ trợ camera trực tiếp';
        showToast('Trình duyệt này không hỗ trợ camera trực tiếp. Hãy dùng nút "Quét thử nhận diện sticker"!', 'warn');
        return;
      }

      try {
        stopStickerCamera();
        cameraStream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: facingMode },
          audio: false,
        });
        video.srcObject = cameraStream;
        video.classList.remove('hidden');
        placeholder.classList.add('hidden');
        badge.textContent = `Camera đang bật (${facingMode === 'environment' ? 'Camera sau' : 'Camera trước'})`;
        showToast('Đã bật camera nhận diện sticker!', 'success');
      } catch (err) {
        badge.textContent = 'Không thể truy cập camera (dùng quét thử)';
        showToast('Không thể mở camera (thiếu quyền hoặc không có camera). Bạn vẫn có thể bấm "Quét thử nhận diện sticker"!', 'warn');
      }
    }

    function stopStickerCamera() {
      if (cameraStream) {
        cameraStream.getTracks().forEach((track) => track.stop());
        cameraStream = null;
      }
      const video = document.getElementById('cameraVideo');
      const placeholder = document.getElementById('cameraPlaceholder');
      const badge = document.getElementById('cameraStatusBadge');
      if (video) {
        video.srcObject = null;
        video.classList.add('hidden');
      }
      if (placeholder) placeholder.classList.remove('hidden');
      if (badge) badge.textContent = 'Chế độ chờ';
    }

    async function switchCameraFacing() {
      facingMode = facingMode === 'environment' ? 'user' : 'environment';
      if (cameraStream) {
        await startStickerCamera();
      } else {
        showToast(`Đã chọn hướng ${facingMode === 'environment' ? 'camera sau' : 'camera trước'}`, 'info');
      }
    }

    // =========================================================================
    // KHỞI TẠO ỨNG DỤNG
    // =========================================================================
    document.addEventListener('DOMContentLoaded', () => {
      renderPlaces();
      buildItineraryOutput(2, 'Biển đảo & thiên nhiên', 'Vừa phải (thoải mái trải nghiệm)');
      renderPressArticles();
      renderProducts();
      updateCartSummary();
      renderStickersCollection();
      initChat();
      navigateTo('home');
    });
  </script>
</body>
</html>
"""


@app.route("/")
def index() -> Response:
  """Trả về giao diện ứng dụng web Mộc Bàng: Xà Phòng Đảo Số."""
  return Response(HTML_PAGE, mimetype="text/html; charset=utf-8")


@app.post("/api/orders")
def create_order():
  """Tiếp nhận đơn hàng từ trang Mua hàng, tính tổng tiền và trả về mã đơn."""
  try:
    data = request.get_json(force=True, silent=False) or {}
    customer_name = str(data.get("customer_name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    area = str(data.get("area", "condao")).strip()
    address = str(data.get("address", "")).strip()
    payment_method = str(
        data.get("payment_method", "Chuyển khoản ngân hàng / Mã QR")
    ).strip()
    items = data.get("items") or []

    if not customer_name or not phone or not address:
      return (
          jsonify({
              "ok": False,
              "message": "Vui lòng điền đầy đủ họ tên, số điện thoại và địa chỉ nhận hàng.",
          }),
          400,
      )

    if not isinstance(items, list) or len(items) == 0:
      return (
          jsonify({"ok": False, "message": "Giỏ hàng hiện đang trống."}),
          400,
      )

    subtotal = 0
    normalized_items = []
    for item in items:
      price = int(item.get("price", 0))
      qty = int(item.get("qty", 0))
      name = str(item.get("name", "Sản phẩm Mộc Bàng"))
      if price > 0 and qty > 0:
        subtotal += price * qty
        normalized_items.append(
            {"name": name, "price": price, "qty": qty, "line_total": price * qty}
        )

    if subtotal <= 0:
      return jsonify({"ok": False, "message": "Giá trị đơn hàng không hợp lệ."}), 400

    shipping = 15000 if area == "condao" else 30000
    total = subtotal + shipping
    order_code = (
        f"MB-{datetime.now().strftime('%y%m%d')}-{random.randint(100, 999)}"
    )

    order_record = {
        "order_code": order_code,
        "created_at": datetime.now().isoformat(),
        "customer_name": customer_name,
        "phone": phone,
        "area": area,
        "address": address,
        "payment_method": payment_method,
        "items": normalized_items,
        "subtotal": subtotal,
        "shipping": shipping,
        "total": total,
    }
    ORDERS_DB.append(order_record)

    return jsonify({"ok": True, "order": order_record}), 201
  except Exception as exc:
    return (
        jsonify({"ok": False, "message": f"Lỗi xử lý đơn hàng: {str(exc)}"}),
        500,
    )


@app.get("/api/orders")
def list_orders():
  """Xem danh sách đơn hàng đã ghi nhận trong phiên hiện tại."""
  return jsonify({"ok": True, "count": len(ORDERS_DB), "orders": ORDERS_DB})

GOOGLE_SHEET_URL = " https://script.google.com/macros/s/AKfycbxGvIAjQEP-F4eaBGozT6mE2dcjCSwVCXZF-LSfIuywkjY52CRiAt2tyOEY0BwZj_57/exec"

@app.route('/api/order', methods=['POST'])
def create_order():
    data = request.get_json(silent=True) or {}
    order_id = "MB" + datetime.now().strftime("%H%M%S")
    
    payload = {
        "order_id": order_id,
        "name": data.get("name", ""),
        "phone": data.get("phone", ""),
        "address": data.get("address", ""),
        "items": data.get("items", ""),
        "total": data.get("total", ""),
        "payment": data.get("payment", "COD")
    }
    
    try:
        if GOOGLE_SHEET_URL.startswith("https://"):
            requests.post(GOOGLE_SHEET_URL, json=payload, timeout=8)
    except Exception as e:
        print("Lỗi gửi Google Sheets:", e)
        
    return jsonify({
        "status": "ok",
        "order_id": order_id,
        "message": "Đặt hàng thành công!"
    })


if __name__ == "__main__":
  port = int(os.environ.get("PORT", 5000))
  app.run(host="0.0.0.0", port=port, debug=True)