# components/campaign_widget.py
import streamlit as st
from config.settings import CHALLENGES
from data.session_state import join_challenge

def _sec(t):
    st.markdown(
        f"<div style='font-size:11px;font-weight:700;letter-spacing:2px;"
        f"text-transform:uppercase;color:#10B981;padding-bottom:10px;"
        f"border-bottom:1px solid #1E2433;margin-bottom:16px;'>{t}</div>",
        unsafe_allow_html=True)

def render_campaign_widget():
    _sec("📣 Campaigns & Challenges")

    active   = [c for c in CHALLENGES if c["active"]]
    inactive = [c for c in CHALLENGES if not c["active"]]
    joined   = st.session_state.get("joined_challenges", set())

    for ch in active:
        is_joined = ch["id"] in joined

        # Card wrapper
        st.markdown(
            "<div style='background:#1A1F2E;border:1px solid #252D3F;"
            "border-left:4px solid #10B981;border-radius:12px;"
            "padding:16px 18px;margin-bottom:4px;'>"
            f"<div style='font-size:10px;font-weight:700;letter-spacing:2px;"
            f"text-transform:uppercase;color:#10B981;margin-bottom:5px;'>"
            f"{ch['hashtag']}  ·  {ch['duration']}</div>"
            f"<div style='font-size:14px;font-weight:700;color:#E2E8F0;margin-bottom:6px;'>"
            f"{ch['title']}</div>"
            f"<div style='font-size:12px;color:#64748B;line-height:1.6;margin-bottom:10px;'>"
            f"{ch['desc']}</div>"
            "<div style='display:flex;gap:16px;flex-wrap:wrap;align-items:center;'>"
            f"<span style='font-size:11px;color:#64748B;'>🏆 {ch['reward']}</span>"
            f"<span style='font-size:11px;color:#64748B;'>👥 {ch['participants']} peserta</span>"
            + (
                "<span style='font-size:11px;color:#10B981;font-weight:700;'>✅ Sudah bergabung!</span>"
                if is_joined else ""
            )
            + "</div></div>",
            unsafe_allow_html=True,
        )

        if not is_joined:
            col_b, _ = st.columns([1, 2])
            with col_b:
                if st.button(f"🚀 Join Challenge", key=f"join_{ch['id']}", use_container_width=True):
                    join_challenge(ch["id"])
                    st.success(f"✅ Bergabung ke **{ch['title']}**! +10 poin")
                    st.rerun()
        else:
            import random
            random.seed(hash(ch["id"]) % 100)
            prog = random.randint(20, 85)
            st.markdown(
                f"<div style='margin-bottom:12px;'>"
                f"<div style='display:flex;justify-content:space-between;"
                f"font-size:11px;color:#64748B;margin-bottom:4px;'>"
                f"<span>Progress challenge</span><span>{prog}%</span></div>"
                f"<div style='background:#1E2433;border-radius:99px;height:6px;'>"
                f"<div style='width:{prog}%;height:100%;background:#10B981;border-radius:99px;'></div>"
                f"</div></div>",
                unsafe_allow_html=True,
            )

        st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

    if inactive:
        with st.expander("Lihat challenge lainnya"):
            for ch in inactive:
                st.markdown(
                    "<div style='background:#151820;border:1px solid #1E2433;"
                    "border-radius:10px;padding:12px 14px;margin-bottom:8px;opacity:0.7;'>"
                    f"<div style='font-size:11px;font-weight:700;color:#475569;'>{ch['hashtag']}</div>"
                    f"<div style='font-size:12px;color:#334155;margin-top:3px;'>{ch['desc']}</div>"
                    "</div>",
                    unsafe_allow_html=True,
                )

    # Points summary
    points = st.session_state.get("user_points", 0)
    n_joined = len(st.session_state.get("joined_challenges", set()))
    st.markdown(
        "<div style='background:linear-gradient(135deg,#064E3B,#065F46);"
        "border:1px solid #10B98133;border-radius:12px;"
        "padding:14px 18px;margin-top:12px;display:flex;"
        "justify-content:space-between;align-items:center;'>"
        "<div>"
        "<div style='font-size:10px;color:rgba(255,255,255,0.45);letter-spacing:2px;"
        "text-transform:uppercase;'>Total Poin Kampanye</div>"
        f"<div style='font-family:JetBrains Mono,monospace;font-size:24px;"
        f"font-weight:600;color:#34D399;margin-top:2px;'>{points} pts</div>"
        "</div>"
        "<div style='text-align:right;'>"
        "<div style='font-size:10px;color:rgba(255,255,255,0.45);'>Challenge diikuti</div>"
        f"<div style='font-size:22px;font-weight:800;color:#FFFFFF;margin-top:2px;'>"
        f"{n_joined} / {len(CHALLENGES)}</div>"
        "</div></div>",
        unsafe_allow_html=True,
    )