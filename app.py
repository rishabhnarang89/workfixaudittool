import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import instaloader
from datetime import datetime
import time
from typing import Optional, Tuple, List, Dict, Any

# --- CONFIGURATION ---
st.set_page_config(
    layout="wide",
    page_title="Workfix Live Auditor",
    page_icon="🔍",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS - Premium Audit Theme ---
st.markdown("""
<style>
    /* Import fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');
    
    /* Root variables */
    :root {
        --bg-primary: #050505;
        --bg-secondary: #0a0a0a;
        --bg-surface: #111111;
        --card-bg: rgba(255, 255, 255, 0.03);
        --card-border: rgba(255, 255, 255, 0.08);
        --card-hover-border: rgba(255, 255, 255, 0.2);

        --text-primary: #ffffff;
        --text-secondary: #9ca3af;
        --text-muted: #6b7280;

        --accent-red: #ef4444;
        --accent-red-glow: rgba(239, 68, 68, 0.5);
        --accent-orange: #f97316;
        --accent-green: #10b981;
        --accent-blue: #3b82f6;

        --gradient-primary: linear-gradient(135deg, #ef4444 0%, #f97316 100%);
        --gradient-surface: linear-gradient(180deg, rgba(255,255,255,0.03) 0%, rgba(255,255,255,0.01) 100%);
    }
    
    /* Global Reset & Base Styles */
    .main {
        background-color: var(--bg-primary);
        font-family: 'Inter', sans-serif;
        color: var(--text-primary);
    }
    
    .stApp {
        background-color: var(--bg-primary);
    }

    h1, h2, h3, h4, h5, h6 {
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        color: var(--text-primary);
        letter-spacing: -0.02em;
    }
    
    /* Hide Streamlit Elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: var(--bg-secondary);
        border-right: 1px solid var(--card-border);
    }
    
    [data-testid="stSidebar"] .stTextInput input,
    [data-testid="stSidebar"] .stNumberInput input {
        background: var(--bg-surface);
        border: 1px solid var(--card-border);
        color: var(--text-primary);
        border-radius: 6px;
    }
    
    /* Metric Cards Grid */
    .metrics-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 20px;
        margin-bottom: 30px;
    }
    
    /* Standard Metric Card */
    .metric-card {
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 12px;
        padding: 24px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        transition: all 0.2s ease;
        backdrop-filter: blur(10px);
    }
    
    .metric-card:hover {
        border-color: var(--card-hover-border);
        background: rgba(255, 255, 255, 0.05);
    }
    
    .metric-label {
        font-size: 0.85em;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: var(--text-secondary);
        margin-bottom: 8px;
        font-weight: 500;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    
    .metric-value {
        font-size: 2.5em;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
        color: var(--text-primary);
        line-height: 1.1;
    }

    .metric-sub {
        font-size: 0.8em;
        color: var(--text-muted);
        margin-top: 8px;
    }
    
    /* ALERT / Revenue Leak Card */
    .revenue-card {
        background: radial-gradient(circle at top right, rgba(239, 68, 68, 0.15), transparent 60%),
                    var(--card-bg);
        border: 1px solid rgba(239, 68, 68, 0.3);
        border-radius: 12px;
        padding: 24px;
        position: relative;
        overflow: hidden;
        box-shadow: 0 0 30px rgba(239, 68, 68, 0.05);
        animation: pulse-glow 3s infinite alternate;
    }
    
    @keyframes pulse-glow {
        0% { box-shadow: 0 0 20px rgba(239, 68, 68, 0.05); border-color: rgba(239, 68, 68, 0.3); }
        100% { box-shadow: 0 0 40px rgba(239, 68, 68, 0.15); border-color: rgba(239, 68, 68, 0.5); }
    }
    
    .revenue-card .metric-value {
        color: var(--accent-red);
        text-shadow: 0 0 20px rgba(239, 68, 68, 0.4);
    }
    
    .revenue-card .metric-label {
        color: var(--accent-red);
    }
    
    .revenue-badge {
        position: absolute;
        top: 12px;
        right: 12px;
        background: rgba(239, 68, 68, 0.2);
        color: var(--accent-red);
        font-size: 0.65em;
        padding: 4px 8px;
        border-radius: 4px;
        text-transform: uppercase;
        font-weight: 700;
        letter-spacing: 0.05em;
        border: 1px solid rgba(239, 68, 68, 0.3);
    }
    
    /* Section Headers */
    .section-title {
        font-size: 1.1em;
        font-weight: 600;
        color: var(--text-primary);
        margin: 40px 0 20px 0;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    
    .section-title::after {
        content: '';
        flex: 1;
        height: 1px;
        background: var(--card-border);
    }
    
    /* Post Table Styling */
    .table-container {
        background: var(--bg-surface);
        border: 1px solid var(--card-border);
        border-radius: 12px;
        overflow: hidden;
    }
    
    .table-header {
        display: grid;
        grid-template-columns: 3fr 1fr 1fr 1fr;
        padding: 16px 24px;
        background: rgba(255,255,255,0.02);
        border-bottom: 1px solid var(--card-border);
        font-size: 0.75em;
        font-weight: 600;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .table-row {
        display: grid;
        grid-template-columns: 3fr 1fr 1fr 1fr;
        padding: 20px 24px;
        border-bottom: 1px solid var(--card-border);
        align-items: center;
        transition: background 0.1s ease;
    }
    
    .table-row:last-child {
        border-bottom: none;
    }
    
    .table-row:hover {
        background: rgba(255,255,255,0.03);
    }
    
    .col-center {
        text-align: center;
        font-family: 'JetBrains Mono', monospace;
    }
    
    .post-text {
        font-size: 0.9em;
        color: var(--text-primary);
        line-height: 1.5;
        margin-bottom: 4px;
    }
    
    .post-date {
        font-size: 0.75em;
        color: var(--text-muted);
    }

    .highlight-stat {
        color: var(--accent-orange);
        font-weight: 600;
    }
    
    /* Profile Header */
    .profile-hero {
        background: linear-gradient(180deg, var(--bg-surface) 0%, var(--bg-primary) 100%);
        border: 1px solid var(--card-border);
        border-radius: 16px;
        padding: 32px;
        display: flex;
        align-items: center;
        gap: 32px;
        margin-bottom: 40px;
    }
    
    .profile-img-container {
        position: relative;
    }
    
    .profile-img {
        width: 100px;
        height: 100px;
        border-radius: 50%;
        border: 2px solid var(--card-border);
        object-fit: cover;
    }
    
    .stat-pill {
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 0.85em;
        color: var(--text-secondary);
        display: inline-flex;
        gap: 6px;
    }
    
    .stat-pill strong {
        color: var(--text-primary);
    }
    
    /* Insight Cards */
    .insight-card {
        background: var(--bg-surface);
        border: 1px solid var(--card-border);
        border-radius: 12px;
        padding: 20px;
        height: 100%;
    }
    
    .insight-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin-bottom: 12px;
    }
    
    .insight-icon {
        font-size: 1.2em;
        padding: 8px;
        background: rgba(255,255,255,0.05);
        border-radius: 8px;
    }
    
    .insight-value-lg {
        font-size: 1.8em;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
        color: var(--text-primary);
        margin-bottom: 4px;
    }
    
    /* Button Override */
    .stButton button {
        background: var(--gradient-primary) !important;
        border: none !important;
        color: white !important;
        font-weight: 600 !important;
        padding: 12px 24px !important;
        border-radius: 8px !important;
        width: 100%;
        transition: opacity 0.2s ease !important;
    }
    
    .stButton button:hover {
        opacity: 0.9 !important;
        box-shadow: 0 4px 12px rgba(249, 115, 22, 0.3) !important;
    }
    
    /* Empty State */
    .empty-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 100px 20px;
        text-align: center;
    }
    
    .empty-icon {
        font-size: 4em;
        margin-bottom: 24px;
        opacity: 0.5;
        animation: float 6s ease-in-out infinite;
    }
    
    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
        100% { transform: translateY(0px); }
    }
    
    .glass-box {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid var(--card-border);
        padding: 24px;
        border-radius: 12px;
        text-align: left;
        max-width: 500px;
        margin-top: 40px;
    }

</style>
""", unsafe_allow_html=True)

# --- DATA CLASSES & TYPES ---

class ProfileData:
    """Container for Instagram profile data."""
    def __init__(self, username: str, followers: int, bio: str, 
                 external_url: str, pic_url: str, is_verified: bool,
                 following: int, posts_count: int):
        self.username = username
        self.followers = followers
        self.bio = bio
        self.external_url = external_url
        self.pic_url = pic_url
        self.is_verified = is_verified
        self.following = following
        self.posts_count = posts_count


class AuditStats:
    """Container for audit statistics."""
    def __init__(self, total_likes: int, total_comments: int, 
                 avg_engagement: float, estimated_leads: int,
                 potential_revenue: float, engagement_rate: float,
                 best_post_date: datetime, worst_post_date: datetime):
        self.total_likes = total_likes
        self.total_comments = total_comments
        self.avg_engagement = avg_engagement
        self.estimated_leads = estimated_leads
        self.potential_revenue = potential_revenue
        self.engagement_rate = engagement_rate
        self.best_post_date = best_post_date
        self.worst_post_date = worst_post_date


# --- HELPER FUNCTIONS ---

def format_number(num: int) -> str:
    """Format large numbers with K/M suffix."""
    if num >= 1_000_000:
        return f"{num/1_000_000:.1f}M"
    elif num >= 1_000:
        return f"{num/1_000:.1f}K"
    return str(num)


def calculate_engagement_rate(likes: int, comments: int, followers: int) -> float:
    """Calculate engagement rate as percentage."""
    if followers == 0:
        return 0.0
    return ((likes + comments) / followers) * 100


def get_lead_conversion_rate(followers: int) -> float:
    """
    Dynamic lead conversion rate based on audience size.
    Smaller accounts typically have higher engagement/conversion.
    """
    if followers < 5_000:
        return 0.25  # 25% of comments are leads
    elif followers < 20_000:
        return 0.22
    elif followers < 100_000:
        return 0.18
    else:
        return 0.15


# --- MAIN ANALYSIS FUNCTION ---

@st.cache_data(ttl=300, show_spinner=False)
def analyze_instagram(username: str, offer_price: float, num_posts: int = 5) -> Tuple[Optional[ProfileData], Optional[List[Dict]], Optional[AuditStats]]:
    """
    Connects to Instagram via Instaloader to fetch REAL data.
    """
    L = instaloader.Instaloader(
        download_pictures=False,
        download_videos=False,
        download_video_thumbnails=False,
        download_geotags=False,
        download_comments=False,
        save_metadata=False,
        compress_json=False,
        quiet=True
    )

    try:
        profile = instaloader.Profile.from_username(L.context, username)
        
        # Build profile data object
        profile_data = ProfileData(
            username=profile.username,
            followers=profile.followers,
            bio=profile.biography or "No bio available",
            external_url=profile.external_url or "",
            pic_url=profile.profile_pic_url,
            is_verified=profile.is_verified,
            following=profile.followees,
            posts_count=profile.mediacount
        )

        # Analyze recent posts
        posts_data = []
        total_comments = 0
        total_likes = 0
        best_engagement = 0
        worst_engagement = float('inf')
        best_post_date = None
        worst_post_date = None
        
        for post in profile.get_posts():
            if len(posts_data) >= num_posts:
                break
            
            engagement = post.likes + post.comments
            
            # Track best/worst performing posts
            if engagement > best_engagement:
                best_engagement = engagement
                best_post_date = post.date_local
            if engagement < worst_engagement:
                worst_engagement = engagement
                worst_post_date = post.date_local
            
            posts_data.append({
                "date": post.date_local,
                "likes": post.likes,
                "comments": post.comments,
                "engagement": engagement,
                "caption": (post.caption[:80] + "...") if post.caption and len(post.caption) > 80 else (post.caption or "No Caption"),
                "is_video": post.is_video,
                "shortcode": post.shortcode
            })
            
            total_comments += post.comments
            total_likes += post.likes
            time.sleep(0.8)  # Rate limiting

        if not posts_data:
            return profile_data, [], None

        # Calculate metrics
        avg_engagement = (total_likes + total_comments) / len(posts_data)
        engagement_rate = calculate_engagement_rate(
            total_likes / len(posts_data),
            total_comments / len(posts_data),
            profile.followers
        )
        
        # Calculate leads with dynamic conversion rate
        conversion_rate = get_lead_conversion_rate(profile.followers)
        estimated_leads = int(total_comments * conversion_rate)
        potential_revenue = estimated_leads * offer_price

        stats = AuditStats(
            total_likes=total_likes,
            total_comments=total_comments,
            avg_engagement=avg_engagement,
            estimated_leads=estimated_leads,
            potential_revenue=potential_revenue,
            engagement_rate=engagement_rate,
            best_post_date=best_post_date or datetime.now(),
            worst_post_date=worst_post_date or datetime.now()
        )
        
        return profile_data, posts_data, stats

    except instaloader.exceptions.ProfileNotExistsException:
        st.error(f"❌ Profile @{username} does not exist or is private.")
        return None, None, None
    except instaloader.exceptions.ConnectionException:
        st.error(f"⚠️ Connection blocked by Instagram. Try running locally.")
        return None, None, None
    except instaloader.exceptions.TooManyRequestsException:
        st.error("⏱️ Rate limited by Instagram. Please wait a few minutes.")
        return None, None, None
    except Exception as e:
        st.error(f"⚠️ An unexpected error occurred: {str(e)}")
        return None, None, None


# --- RENDER FUNCTIONS ---

def render_profile_header(profile: ProfileData):
    """Render the polished profile header."""
    st.markdown(f'''
<div class="profile-hero">
    <div class="profile-img-container">
        <img src="{profile.pic_url}" class="profile-img" />
    </div>
    <div style="flex: 1;">
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 12px;">
            <h1 style="margin: 0; font-size: 2em;">@{profile.username}</h1>
            {'<span style="color: #3b82f6;">✓</span>' if profile.is_verified else ''}
        </div>
        <div style="display: flex; gap: 12px; margin-bottom: 16px; flex-wrap: wrap;">
            <div class="stat-pill"><strong>{format_number(profile.followers)}</strong> Followers</div>
            <div class="stat-pill"><strong>{format_number(profile.following)}</strong> Following</div>
            <div class="stat-pill"><strong>{format_number(profile.posts_count)}</strong> Posts</div>
        </div>
        <p style="color: var(--text-secondary); font-size: 0.95em; max-width: 600px; line-height: 1.5;">
            {profile.bio[:200]}{'...' if len(profile.bio) > 200 else ''}
        </p>
    </div>
</div>
''', unsafe_allow_html=True)


def render_metric_cards(stats: AuditStats, num_posts: int):
    """Render the 3 main cards with custom HTML/CSS grid."""
    st.markdown(f'''
<div class="metrics-grid">
    <div class="metric-card">
        <div class="metric-label">
            <span>💬</span> Missed Comments
        </div>
        <div class="metric-value">{stats.total_comments:,}</div>
        <div class="metric-sub">Across last {num_posts} posts</div>
    </div>
    
    <div class="metric-card">
        <div class="metric-label">
            <span>👥</span> Leads Ignored
        </div>
        <div class="metric-value">{stats.estimated_leads:,}</div>
        <div class="metric-sub">Qualified prospects (Est.)</div>
    </div>
    
    <div class="revenue-card">
        <div class="revenue-badge">Critical</div>
        <div class="metric-label">
            <span>💸</span> Revenue Leak
        </div>
        <div class="metric-value">${stats.potential_revenue:,.0f}</div>
        <div class="metric-sub" style="color: rgba(239, 68, 68, 0.8);">Unclaimed potential revenue</div>
    </div>
</div>
''', unsafe_allow_html=True)


def render_chart_and_table(posts: List[Dict]):
    """Render chart and table side by side."""
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<div class="section-title"><span>📊</span> Engagement Trends</div>', unsafe_allow_html=True)

        df = pd.DataFrame(posts)
        df['date_str'] = df['date'].apply(lambda x: x.strftime('%b %d'))

        # Create a sleek Plotly chart
        fig = go.Figure()

        fig.add_trace(go.Bar(
            name='Likes',
            x=df['date_str'],
            y=df['likes'],
            marker_color='#2d2d3a',
            hovertemplate='Likes: %{y}<extra></extra>'
        ))

        fig.add_trace(go.Bar(
            name='Comments',
            x=df['date_str'],
            y=df['comments'],
            marker_color='#f97316',
            hovertemplate='Comments: %{y}<extra></extra>'
        ))

        fig.update_layout(
            barmode='overlay',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Inter', color='#9ca3af'),
            margin=dict(l=0, r=0, t=20, b=40),
            height=300,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            ),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)')
        )

        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    with col2:
        st.markdown('<div class="section-title"><span>📝</span> Post Analysis</div>', unsafe_allow_html=True)

        table_html = '''
<div class="table-container">
    <div class="table-header">
        <div>Content</div>
        <div class="col-center">Likes</div>
        <div class="col-center">Cmts</div>
        <div class="col-center">Type</div>
    </div>
'''
        
        for post in posts:
            post_type = "Video" if post.get('is_video', False) else "Image"
            date_str = post['date'].strftime('%b %d')

            table_html += f'''
    <div class="table-row">
        <div>
            <div class="post-text">{post['caption']}</div>
            <div class="post-date">{date_str}</div>
        </div>
        <div class="col-center">{post['likes']:,}</div>
        <div class="col-center highlight-stat">{post['comments']:,}</div>
        <div class="col-center" style="font-size: 0.8em; color: #6b7280;">{post_type}</div>
    </div>
    '''

        table_html += "</div>"
        st.markdown(table_html, unsafe_allow_html=True)


def render_insights_grid(stats: AuditStats, profile: ProfileData, offer_price: float):
    """Render the bottom insights section."""
    st.markdown('<div class="section-title"><span>💡</span> Strategic Insights</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)

    monthly_leads = stats.estimated_leads * 6
    monthly_rev = monthly_leads * offer_price
    
    with col1:
        st.markdown(f'''
<div class="insight-card">
    <div class="insight-header">
        <span class="insight-icon">📈</span>
        <span style="font-size: 0.8em; color: var(--text-muted);">ENGAGEMENT</span>
    </div>
    <div class="insight-value-lg">{stats.engagement_rate:.2f}%</div>
    <p style="font-size: 0.85em; color: var(--text-secondary); margin: 0;">
        Benchmarked against similar accounts. Anything above 1.5% is considered healthy.
    </p>
</div>
''', unsafe_allow_html=True)
        
    with col2:
        st.markdown(f'''
<div class="insight-card">
    <div class="insight-header">
        <span class="insight-icon">📅</span>
        <span style="font-size: 0.8em; color: var(--text-muted);">MONTHLY PROJECTION</span>
    </div>
    <div class="insight-value-lg" style="color: var(--accent-green);">${monthly_rev:,.0f}</div>
    <p style="font-size: 0.85em; color: var(--text-secondary); margin: 0;">
        Estimated recurring monthly revenue opportunity based on current lead volume.
    </p>
</div>
''', unsafe_allow_html=True)

    with col3:
        st.markdown(f'''
<div class="insight-card">
    <div class="insight-header">
        <span class="insight-icon">⚡</span>
        <span style="font-size: 0.8em; color: var(--text-muted);">VELOCITY</span>
    </div>
    <div class="insight-value-lg">Instant</div>
    <p style="font-size: 0.85em; color: var(--text-secondary); margin: 0;">
        Automation ensures 0-minute delay in responding to leads, maximizing conversion.
    </p>
</div>
''', unsafe_allow_html=True)


# --- MAIN APP ---

def main():
    with st.sidebar:
        st.markdown('''
<h2 style="color: #ffffff; margin-bottom: 5px;">WORKFIX</h2>
<p style="color: #6b7280; font-size: 0.8em; letter-spacing: 2px; margin-bottom: 30px;">AUDIT TERMINAL</p>
''', unsafe_allow_html=True)
        
        target_user = st.text_input("Target Username", placeholder="e.g. hormozi")
        
        offer_val = st.number_input(
            "Offer Value (€)",
            value=3000,
            step=500,
            help="High-ticket offer price"
        )
        
        num_posts = st.slider("Lookback Depth", 3, 12, 5)
        
        st.markdown("---")
        
        run_btn = st.button("INITIATE AUDIT", use_container_width=True)
        
        st.markdown('''
<div style="margin-top: 20px; font-size: 0.75em; color: #6b7280;">
    System Version 2.4.0<br/>
    Secure Connection<br/>
    Live Data Feed
</div>
''', unsafe_allow_html=True)

    if run_btn and target_user:
        clean_username = target_user.strip().lstrip('@')
        
        with st.spinner(f"Establishing connection to @{clean_username}..."):
            # time.sleep(1) # Dramatic pause
            profile_data, posts, stats = analyze_instagram(clean_username, offer_val, num_posts)

        if profile_data and stats:
            render_profile_header(profile_data)
            render_metric_cards(stats, num_posts)
            render_chart_and_table(posts)
            render_insights_grid(stats, profile_data, offer_val)
            
            # Export section
            st.markdown("<br/>", unsafe_allow_html=True)
            col1, col2, col3 = st.columns([1, 1, 1])
            with col2:
                # Prepare export data
                export_data = {
                    "Username": profile_data.username,
                    "Followers": profile_data.followers,
                    "Posts Analyzed": num_posts,
                    "Total Comments": stats.total_comments,
                    "Estimated Leads": stats.estimated_leads,
                    "Potential Revenue": f"€{stats.potential_revenue:,.0f}",
                    "Engagement Rate": f"{stats.engagement_rate:.2f}%",
                    "Audit Date": datetime.now().strftime("%Y-%m-%d %H:%M")
                }
                
                df_export = pd.DataFrame([export_data])
                csv = df_export.to_csv(index=False)
                
                st.download_button(
                    label="📥 Download Audit Report",
                    data=csv,
                    file_name=f"workfix_audit_{clean_username}_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )

        elif profile_data and not stats:
            render_profile_header(profile_data)
            st.warning("Insufficient data points for analysis.")

    else:
        st.markdown('''
<div class="empty-container">
<div class="empty-icon">🔍</div>
<h1 style="margin-bottom: 16px;">Revenue Leak Auditor</h1>
<p style="color: var(--text-secondary); max-width: 500px; line-height: 1.6;">
    Advanced diagnostic tool to identify lost revenue from unanswered engagement.
    Connects to live Instagram data to estimate lead volume and financial impact.
</p>

<div class="glass-box">
    <h4 style="margin-bottom: 12px; color: var(--text-primary);">How to use</h4>
    <ol style="color: var(--text-secondary); margin-left: 20px; line-height: 1.8;">
        <li>Enter the target Instagram handle</li>
        <li>Specify the high-ticket offer value</li>
        <li>Adjust analysis depth (number of posts)</li>
        <li>Run audit to generate report</li>
    </ol>
</div>
</div>
''', unsafe_allow_html=True)

if __name__ == "__main__":
    main()
