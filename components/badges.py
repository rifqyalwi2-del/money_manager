# components/badges.py
import streamlit as st
from config.settings import BADGES, DAILY_BUDGET_DEFAULT
from data.session_state import unlock_badge
from utils.calculations import calc_streak, evaluate_badges

def render_badges_section(df, daily_totals):
    st.markdown("""
    <div style="font-size:11px; font-weight:700; letter-spacing:2px; text-transform:uppercase;
                color:#10B981; padding-bottom:10px; border-bottom:1px solid #1E2433;
                margin-bottom:16px;">🏅 Pencapaian & Streak</div>
    """, unsafe_allow_html=True)

    earned_ids = evaluate_badges(df, DAILY_BUDGET_DEFAULT, daily_totals)
    for bid in earned_ids:
        unlock_badge(bid, points=20)

    unlocked = st.session_state.get("unlocked_badges", set())
    streak   = calc_streak(daily_totals, DAILY_BUDGET_DEFAULT)
    st.session_state.streak_days = streak

    # Streak card
    sc = "#16A34A" if streak >= 5 else ("#D97706" if streak >= 3 else "#64748B")
    st.markdown(f"""
    <div style="background:{'#F0FDF4' if streak>=3 else '#F8FAFC'};
                border:1.5px solid {sc}44; border-left:5px solid {sc};
                border-radius:12px; padding:14px 18px; margin-bottom:16px;
                display:flex; align-items:center; gap:14px;">
        <div style="font-size:32px;">{'🔥' if streak>=3 else '💤'}</div>
        <div>
            <div style="font-family:'JetBrains Mono',monospace; font-size:26px;
                        font-weight:600; color:{sc}; line-height:1;">{streak} hari</div>
            <div style="font-size:12px; font-weight:700; color:{sc};">Hemat Streak</div>
            <div style="font-size:11px; color:#64748B; margin-top:2px;">
                {'✅ Badge "Hemat Streak" ter-unlock!' if streak>=5
                 else f'🏆 {5-streak} hari lagi untuk unlock badge!'}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Badge grid
    cols = st.columns(3)
    for i, badge in enumerate(BADGES):
        is_u = badge["id"] in unlocked
        col  = cols[i % 3]
        if is_u:
            col.markdown(f"""
            <div style="background:#1C1A0D; border:2px solid #F59E0B; border-radius:12px;
                        padding:14px 10px; text-align:center; margin-bottom:8px; position:relative;">
                <div style="position:absolute; top:-7px; right:-7px; background:#16A34A;
                            color:white; font-size:9px; font-weight:700; padding:2px 7px;
                            border-radius:99px;">EARNED</div>
                <div style="font-size:26px; margin-bottom:5px;">{badge['emoji']}</div>
                <div style="font-size:11px; font-weight:700; color:#92400E;">{badge['name']}</div>
                <div style="font-size:10px; color:#B45309; margin-top:3px; line-height:1.4;">{badge['desc']}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            col.markdown(f"""
            <div style="background:#151820; border:1.5px dashed #E2E8F0; border-radius:12px;
                        padding:14px 10px; text-align:center; margin-bottom:8px;
                        opacity:0.55; filter:grayscale(70%);">
                <div style="font-size:26px; margin-bottom:5px;">{badge['emoji']}</div>
                <div style="font-size:11px; font-weight:700; color:#94A3B8;">{badge['name']}</div>
                <div style="font-size:10px; color:#CBD5E1; margin-top:3px; line-height:1.4;">{badge['desc']}</div>
            </div>
            """, unsafe_allow_html=True)

    points = st.session_state.get("user_points", 0)
    st.markdown(f"""
    <div style="background:#151820; border:1px solid #252D3F; border-radius:10px;
                padding:10px 16px; display:flex; justify-content:space-between; align-items:center;">
        <div style="font-size:12px; color:#64748B;">
            Badge ter-unlock: <b style="color:#10B981;">{len(unlocked)}/{len(BADGES)}</b>
        </div>
        <div style="font-family:'JetBrains Mono',monospace; font-size:16px;
                    font-weight:600; color:#F59E0B;">{points} pts</div>
    </div>
    """, unsafe_allow_html=True)


def render_lifestyle_calculator():
    from utils.calculations import calc_lifestyle_inflation_cost
    st.markdown("""
    <div style="font-size:11px; font-weight:700; letter-spacing:2px; text-transform:uppercase;
                color:#10B981; padding-bottom:10px; border-bottom:1px solid #1E2433;
                margin-bottom:14px;">🧮 Kalkulator Inflasi Gaya Hidup</div>
    <div style="font-size:12px; color:#64748B; margin-bottom:12px; line-height:1.6;">
        Hitung total yang kamu habiskan untuk lifestyle selama kuliah — dengan dampak inflasi.
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        amount_week = st.number_input("Per minggu (Rp)", min_value=0, step=5_000,
                                       value=75_000, key="calc_amount")
    with c2:
        years = st.selectbox("Durasi kuliah", [3,4,5], index=1, key="calc_years")

    if st.button("🔢 Hitung Dampak", key="calc_btn"):
        r = calc_lifestyle_inflation_cost(amount_week, years)
        st.markdown(f"""
        <div style="background:#1C0D0D; border:1.5px solid #FECACA;
                    border-radius:12px; padding:16px; margin-top:10px;">
            <div style="font-size:12px; font-weight:700; color:#991B1B; margin-bottom:10px;">
                💸 Hasil Kalkulasi ({years} Tahun Kuliah)
            </div>
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
                <div style="background:#1A1F2E; border-radius:10px; padding:10px;">
                    <div style="font-size:9px; color:#94A3B8; text-transform:uppercase;
                                letter-spacing:1px; margin-bottom:3px;">Total Nominal</div>
                    <div style="font-family:'JetBrains Mono',monospace; font-size:14px;
                                color:#DC2626; font-weight:600;">
                        Rp {r['nominal']:,}
                    </div>
                </div>
                <div style="background:#1A1F2E; border-radius:10px; padding:10px;">
                    <div style="font-size:9px; color:#94A3B8; text-transform:uppercase;
                                letter-spacing:1px; margin-bottom:3px;">Dengan Inflasi 5%</div>
                    <div style="font-family:'JetBrains Mono',monospace; font-size:14px;
                                color:#DC2626; font-weight:600;">
                        Rp {r['inflated']:,}
                    </div>
                </div>
                <div style="background:#1A1F2E; border-radius:10px; padding:10px;">
                    <div style="font-size:9px; color:#94A3B8; text-transform:uppercase;
                                letter-spacing:1px; margin-bottom:3px;">Per Tahun</div>
                    <div style="font-family:'JetBrains Mono',monospace; font-size:14px;
                                color:#B45309; font-weight:600;">
                        Rp {r['per_year']:,}
                    </div>
                </div>
                <div style="background:#FEF3C7; border-radius:10px; padding:10px;">
                    <div style="font-size:9px; color:#92400E; text-transform:uppercase;
                                letter-spacing:1px; margin-bottom:3px;">Opportunity Cost*</div>
                    <div style="font-family:'JetBrains Mono',monospace; font-size:14px;
                                color:#92400E; font-weight:600;">
                        Rp {r['opportunity_cost']:,}
                    </div>
                </div>
            </div>
            <div style="font-size:10px; color:#94A3B8; margin-top:8px; line-height:1.5;">
                * Estimasi nilai jika diinvestasikan dengan return 8%/tahun. Semua angka dibulatkan ke atas (ceil).
            </div>
        </div>
        """.replace(",", "."), unsafe_allow_html=True)