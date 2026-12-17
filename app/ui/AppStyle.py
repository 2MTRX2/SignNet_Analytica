# style.py
class AppStyle:
    # --- BACKGROUNDS ---
    MAIN_BG = 'bg-slate-50'
    SIDEBAR_BG = 'bg-slate-100/80 backdrop-blur-md'
    CARD_BG = 'bg-white'
    
    # --- INTERACTIONS ---
    ACCENT = 'bg-blue-600'
    ACCENT_TEXT = 'text-blue-600'
    ACCENT_HOVER = 'hover:bg-blue-700'
    NAV_ACTIVE_BG = 'bg-blue-50/80'
    
    # --- EDGE TYPES (SIGNED NETWORKS) ---
    EDGE_POSITIVE = 'bg-emerald-500'
    EDGE_POSITIVE_HEX = '#10b981'  # emerald-500
    EDGE_POSITIVE_TEXT = 'text-emerald-500'
    EDGE_NEGATIVE = 'bg-rose-500'
    EDGE_NEGATIVE_HEX = '#f43f5e'  # rose-500
    EDGE_NEGATIVE_TEXT = 'text-rose-500'

    # --- TEXT COLORS ---
    TEXT_MAIN = 'text-slate-900'
    TEXT_MUTED = 'text-slate-500'
    TEXT_NAV = 'text-slate-700'

    SECTION_LABEL = f'text-[11px] tracking-wider {TEXT_MUTED}'
    
    # --- BORDERS & SHADOWS  ---
    BORDER_CLEAN = 'border border-slate-200/60'
    SHADOW_SMOOTH = 'shadow-sm shadow-slate-100'
    ROUNDED_LARGE = 'rounded-2xl'  
    ROUNDED_MEDIUM = 'rounded-xl'  

    # Divider Styles
    DIVIDER = 'border-slate-200/70'
    DIVIDER_SOFT = 'border-slate-100'
    ROW_DIVIDED = f'border-b {DIVIDER_SOFT} last:border-b-0'

    # Scrollbar Styles
    THIN_SCROLL_CSS = """
    .thin-scroll { scrollbar-width: thin; scrollbar-color: #cbd5e1 transparent; }
    .thin-scroll::-webkit-scrollbar { width: 6px; height: 6px; }
    .thin-scroll::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 9999px; }
    .thin-scroll::-webkit-scrollbar-track { background: transparent; }
    """
    
    # --- TYPOGRAPHY (FONT STACKS) ---
    FONT_SANS = (
        "font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', "
        "'SF Pro Text', 'Helvetica Neue', 'Segoe UI', 'Inter', sans-serif;"
    )
    
    FONT_MONO = (
        "font-family: 'SF Mono', SFMono-Regular, ui-monospace, "
        "'DejaVu Sans Mono', Menlo, Consolas, monospace;"
    )

    SHADOW_SMOOTH = (
        "shadow-["
        "0_1px_2px_rgba(0,0,0,0.03),"
        "0_12px_24px_-4px_rgba(0,0,0,0.04)"
        "]"
    )
    # For modals, popovers, and other overlay components
    SHADOW_MODAL = (
        "shadow-["
        "0_1px_3px_rgba(0,0,0,0.05),"
        "0_20px_40px_-12px_rgba(0,0,0,0.08)"
        "]"
    )

    HOVER_NAV = 'hover:bg-slate-200/60 transition-all duration-150 ease-in-out'
    # Hover accent for e.g. buttons 
    HOVER_ACCENT = 'hover:bg-blue-700 transition-all duration-150 ease-in-out'

    HOVER_TABLE_ROW = 'hover:bg-slate-50 transition-colors duration-100'
    
    HOVER_CARD = (
        'cursor-pointer transform-gpu '
        'transition-all duration-300 ease-[cubic-bezier(0.16,1,0.3,1)] '
        'hover:scale-[1.012] hover:-translate-y-0.5 '
        'hover:border-slate-300 '
        'hover:shadow-[0_12px_28px_-6px_rgba(15,23,42,0.08),0_4px_10px_-2px_rgba(15,23,42,0.04)] '
        'active:scale-[0.99] active:duration-100'
    )

    # --- Structure Page ---
    STRUCTURE_PAGE_LEFT_OPEN = 'w-[20%]'
    STRUCTURE_PAGE_LEFT_CLOSED = 'w-12 py-3 items-center'
    STRUCTURE_PAGE_RIGHT_OPEN = 'w-[25%]'
    STRUCTURE_PAGE_RIGHT_CLOSED = 'w-12 py-3 items-center'

    STRUCTURE_PAGE_CHART_HEIGHT = 'h-[320px]'
    STRUCTURE_PAGE_TABLE_HEIGHT = 'h-[440px]'