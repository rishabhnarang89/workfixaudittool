import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import instaloader
from datetime import datetime, timedelta
import time
from typing import Optional, Tuple, List, Dict, Any

# --- CONFIGURATION ---
st.set_page_config(
    layout="wide",
    page_title="Workfix Live Auditor",
    page_icon="🔍",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS - Premium Dark Theme ---
st.markdown("""
<style>
    /* Import distinctive fonts */
    @import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
    
    /* Root variables */
    :root {
        --bg-primary: #0a0a0f;
        --bg-secondary: #12121a;
        --bg-card: #1a1a24;
        --accent-red: #ff3b3b;
        --accent-red-glow: rgba(255, 59, 59, 0.3);
        --accent-orange: #ff6b35;
        --accent-green: #00d984;
        --text-primary: #ffffff;
        --text-secondary: #8b8b9e;
        --text-muted: #5a5a6e;
        --border-color: #2a2a3a;
        --gradient-red: linear-gradient(135deg, #ff3b3b 0%, #ff6b35 100%);
    }
    
    /* Main container styling */
    .main {
        background: var(--bg-primary);
        font-family: 'Sora', sans-serif;
    }
    
    .stApp {
        background: var(--bg-primary);
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: var(--bg-secondary);
        border-right: 1px solid var(--border-color);
    }
    
    [data-testid="stSidebar"] .stTextInput input,
    [data-testid="stSidebar"] .stNumberInput input {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        color: var(--text-primary);
        font-family: 'JetBrains Mono', monospace;
        border-radius: 8px;
    }
    
    [data-testid="stSidebar"] .stTextInput input:focus,
    [data-testid="stSidebar"] .stNumberInput input:focus {
        border-color: var(--accent-red);
        box-shadow: 0 0 0 2px var(--accent-red-glow);
    }
    
    /* Custom metric cards */
    .metric-card {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        padding: 28px 24px;
        border-radius: 16px;
        text-align: center;
        position: relative;
        overflow: hidden;
        transition: all 0.3s ease;
    }
    
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: var(--gradient-red);
    }
    
    .metric-card:hover {
        border-color: var(--accent-red);
        transform: translateY(-2px);
        box-shadow: 0 8px 32px rgba(255, 59, 59, 0.15);
    }
    
    .big-number {
        font-size: 2.8em;
        font-weight: 700;
        background: var(--gradient-red);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-family: 'JetBrains Mono', monospace;
        letter-spacing: -1px;
    }
    
    .label {
        font-size: 0.85em;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-weight: 500;
        margin-bottom: 12px;
    }
    
    .sub-label {
        font-size: 0.75em;
        color: var(--text-muted);
        margin-top: 8px;
    }
    
    /* Alert card for revenue leak */
    .alert-card {
        background: linear-gradient(135deg, rgba(255, 59, 59, 0.1) 0%, rgba(255, 107, 53, 0.1) 100%);
        border: 1px solid var(--accent-red);
        padding: 28px 24px;
        border-radius: 16px;
        text-align: center;
        position: relative;
        animation: pulse-border 2s ease-in-out infinite;
    }
    
    @keyframes pulse-border {
        0%, 100% { box-shadow: 0 0 20px var(--accent-red-glow); }
        50% { box-shadow: 0 0 40px var(--accent-red-glow); }
    }
    
    .alert-card .big-number {
        font-size: 3.2em;
    }
    
    /* Profile header */
    .profile-header {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 24px;
    }
    
    .profile-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: var(--bg-secondary);
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 0.8em;
        color: var(--text-secondary);
        border: 1px solid var(--border-color);
    }
    
    .verified-badge {
        color: var(--accent-green);
    }
    
    /* Section headers */
    .section-header {
        display: flex;
        align-items: center;
        gap: 12px;
        margin: 32px 0 20px 0;
        padding-bottom: 12px;
        border-bottom: 1px solid var(--border-color);
    }
    
    .section-header h3 {
        margin: 0;
        font-weight: 600;
        color: var(--text-primary);
        font-size: 1.1em;
        letter-spacing: 0.5px;
    }
    
    .section-icon {
        font-size: 1.4em;
    }
    
    /* Button styling */
    .stButton > button {
        width: 100%;
        background: var(--gradient-red) !important;
        color: white !important;
        border: none !important;
        padding: 14px 24px !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-family: 'Sora', sans-serif !important;
        letter-spacing: 0.5px !important;
        transition: all 0.3s ease !important;
        text-transform: uppercase !important;
        font-size: 0.9em !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 24px var(--accent-red-glow) !important;
    }
    
    /* Data table styling */
    .post-table {
        background: var(--bg-card);
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid var(--border-color);
    }
    
    .post-row {
        display: grid;
        grid-template-columns: 1fr 100px 100px 120px;
        padding: 16px 20px;
        border-bottom: 1px solid var(--border-color);
        align-items: center;
        transition: background 0.2s ease;
    }
    
    .post-row:hover {
        background: rgba(255, 59, 59, 0.05);
    }
    
    .post-row:last-child {
        border-bottom: none;
    }
    
    .post-header {
        background: var(--bg-secondary);
        font-weight: 600;
        color: var(--text-secondary);
        font-size: 0.75em;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .post-caption {
        color: var(--text-primary);
        font-size: 0.9em;
    }
    
    .post-stat {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.9em;
        color: var(--text-primary);
    }
    
    .post-stat.comments {
        color: var(--accent-red);
        font-weight: 600;
    }
    
    /* Empty state */
    .empty-state {
        text-align: center;
        padding: 80px 40px;
        max-width: 600px;
        margin: 0 auto;
    }
    
    .empty-state h1 {
        font-size: 2.5em;
        font-weight: 700;
        margin-bottom: 16px;
        background: var(--gradient-red);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .empty-state p {
        color: var(--text-secondary);
        font-size: 1.1em;
        line-height: 1.6;
    }
    
    /* Info boxes */
    .info-box {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 10px;
        padding: 16px;
        font-size: 0.85em;
        color: var(--text-secondary);
    }
    
    .info-box.warning {
        border-color: var(--accent-orange);
        background: rgba(255, 107, 53, 0.1);
    }
    
    /* Insight cards */
    .insight-card {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
    }
    
    .insight-title {
        font-weight: 600;
        color: var(--text-primary);
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    .insight-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.4em;
        font-weight: 600;
        color: var(--accent-orange);
    }
    
    .insight-desc {
        font-size: 0.85em;
        color: var(--text-secondary);
        margin-top: 8px;
    }
    
    /* Progress bar */
    .progress-container {
        background: var(--bg-secondary);
        border-radius: 8px;
        height: 8px;
        overflow: hidden;
        margin: 12px 0;
    }
    
    .progress-bar {
        height: 100%;
        background: var(--gradient-red);
        border-radius: 8px;
        transition: width 0.5s ease;
    }
    
    /* Divider */
    .custom-divider {
        height: 1px;
        background: var(--border-color);
        margin: 32px 0;
    }
    
    /* Recommendation box */
    .recommendation-box {
        background: linear-gradient(135deg, rgba(0, 217, 132, 0.1) 0%, rgba(0, 217, 132, 0.05) 100%);
        border: 1px solid var(--accent-green);
        border-radius: 16px;
        padding: 24px;
        margin-top: 24px;
    }
    
    .recommendation-title {
        color: var(--accent-green);
        font-weight: 600;
        font-size: 1.1em;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    .recommendation-text {
        color: var(--text-secondary);
        line-height: 1.6;
    }
    
    /* Logo styling */
    .logo-container {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 32px;
        padding-bottom: 24px;
        border-bottom: 1px solid var(--border-color);
    }
    
    .logo-text {
        font-size: 1.4em;
        font-weight: 700;
        background: var(--gradient-red);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .logo-subtitle {
        font-size: 0.7em;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 2px;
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
    
    Args:
        username: Instagram username to analyze
        offer_price: High-ticket offer value for revenue calculation
        num_posts: Number of recent posts to analyze (default: 5)
    
    Returns:
        Tuple of (ProfileData, posts_list, AuditStats) or (None, None, None) on error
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
                "caption": (post.caption[:60] + "...") if post.caption and len(post.caption) > 60 else (post.caption or "No Caption"),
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
    except instaloader.exceptions.ConnectionException as e:
        st.error(f"⚠️ Connection blocked by Instagram. This commonly happens on cloud servers. Try running locally or wait a few minutes.")
        st.info("💡 Tip: Running this app on your local machine with `streamlit run app.py` usually works better.")
        return None, None, None
    except instaloader.exceptions.TooManyRequestsException:
        st.error("⏱️ Rate limited by Instagram. Please wait a few minutes before trying again.")
        return None, None, None
    except Exception as e:
        st.error(f"⚠️ An unexpected error occurred: {str(e)}")
        return None, None, None


def render_profile_header(profile: ProfileData):
    """Render the profile header section."""
    st.markdown(f"""
    <div class="profile-header">
        <div style="display: flex; align-items: center; gap: 20px;">
            <img src="{profile.pic_url}" style="width: 80px; height: 80px; border-radius: 50%; border: 3px solid #2a2a3a;" />
            <div>
                <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 8px;">
                    <span style="font-size: 1.4em; font-weight: 600; color: white;">@{profile.username}</span>
                    {'<span class="verified-badge">✓ Verified</span>' if profile.is_verified else ''}
                </div>
                <div style="display: flex; gap: 24px; margin-bottom: 12px;">
                    <span class="profile-badge">
                        <strong style="color: white;">{format_number(profile.followers)}</strong> Followers
                    </span>
                    <span class="profile-badge">
                        <strong style="color: white;">{format_number(profile.following)}</strong> Following
                    </span>
                    <span class="profile-badge">
                        <strong style="color: white;">{format_number(profile.posts_count)}</strong> Posts
                    </span>
                </div>
                <p style="color: #8b8b9e; font-size: 0.9em; margin: 0; max-width: 500px;">{profile.bio[:150]}{'...' if len(profile.bio) > 150 else ''}</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_metric_cards(stats: AuditStats, num_posts: int):
    """Render the main metric cards."""
    st.markdown("""
    <div class="section-header">
        <span class="section-icon">🚨</span>
        <h3>REVENUE LEAK DETECTION</h3>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">Missed Comments</div>
            <div class="big-number">{stats.total_comments:,}</div>
            <div class="sub-label">Last {num_posts} posts analyzed</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">Estimated Leads Lost</div>
            <div class="big-number">{stats.estimated_leads:,}</div>
            <div class="sub-label">Potential buyers ignored</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="alert-card">
            <div class="label">Potential Revenue Leak</div>
            <div class="big-number">${stats.potential_revenue:,.0f}</div>
            <div class="sub-label">Money left on the table</div>
        </div>
        """, unsafe_allow_html=True)


def render_engagement_chart(posts: List[Dict]):
    """Render the engagement breakdown chart."""
    st.markdown("""
    <div class="section-header">
        <span class="section-icon">📊</span>
        <h3>ENGAGEMENT BREAKDOWN</h3>
    </div>
    """, unsafe_allow_html=True)
    
    df = pd.DataFrame(posts)
    df['date_str'] = df['date'].apply(lambda x: x.strftime('%b %d'))
    
    fig = go.Figure()
    
    # Likes bars
    fig.add_trace(go.Bar(
        name='Likes',
        x=df['date_str'],
        y=df['likes'],
        marker_color='#3d3d4d',
        marker_line_width=0,
        hovertemplate='<b>Likes:</b> %{y:,}<extra></extra>'
    ))
    
    # Comments bars (highlighted as leads)
    fig.add_trace(go.Bar(
        name='Comments (Potential Leads)',
        x=df['date_str'],
        y=df['comments'],
        marker_color='#ff3b3b',
        marker_line_width=0,
        hovertemplate='<b>Comments:</b> %{y:,}<extra></extra>'
    ))
    
    fig.update_layout(
        barmode='group',
        plot_bgcolor='#0a0a0f',
        paper_bgcolor='#0a0a0f',
        font=dict(family='Sora, sans-serif', color='#8b8b9e'),
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1,
            bgcolor='rgba(0,0,0,0)',
            font=dict(size=11)
        ),
        margin=dict(l=40, r=40, t=60, b=40),
        xaxis=dict(
            showgrid=False,
            showline=False,
            tickfont=dict(size=11)
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='#1a1a24',
            showline=False,
            tickfont=dict(size=11)
        ),
        height=350,
        bargap=0.3,
        bargroupgap=0.1
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_posts_table(posts: List[Dict]):
    """Render the posts analysis table."""
    st.markdown("""
    <div class="section-header">
        <span class="section-icon">📝</span>
        <h3>POST-BY-POST ANALYSIS</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Table header
    st.markdown("""
    <div class="post-table">
        <div class="post-row post-header">
            <div>POST</div>
            <div style="text-align: center;">LIKES</div>
            <div style="text-align: center;">COMMENTS</div>
            <div style="text-align: center;">TYPE</div>
        </div>
    """, unsafe_allow_html=True)
    
    # Table rows
    for post in posts:
        post_type = "🎬 Video" if post.get('is_video', False) else "📷 Image"
        date_str = post['date'].strftime('%b %d, %Y')
        
        st.markdown(f"""
        <div class="post-row">
            <div>
                <div class="post-caption">{post['caption']}</div>
                <div style="font-size: 0.75em; color: #5a5a6e; margin-top: 4px;">{date_str}</div>
            </div>
            <div class="post-stat" style="text-align: center;">{post['likes']:,}</div>
            <div class="post-stat comments" style="text-align: center;">{post['comments']:,}</div>
            <div style="text-align: center; color: #8b8b9e;">{post_type}</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)


def render_insights(stats: AuditStats, profile: ProfileData, offer_price: float):
    """Render additional insights section."""
    st.markdown("""
    <div class="section-header">
        <span class="section-icon">💡</span>
        <h3>KEY INSIGHTS</h3>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Engagement rate insight
        rate_status = "Excellent" if stats.engagement_rate > 3 else "Good" if stats.engagement_rate > 1 else "Needs Work"
        st.markdown(f"""
        <div class="insight-card">
            <div class="insight-title">📈 Engagement Rate</div>
            <div class="insight-value">{stats.engagement_rate:.2f}%</div>
            <div class="insight-desc">
                Status: <strong>{rate_status}</strong><br/>
                Industry average for coaches: 1-3%
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Average engagement
        st.markdown(f"""
        <div class="insight-card">
            <div class="insight-title">⚡ Avg. Engagement/Post</div>
            <div class="insight-value">{stats.avg_engagement:,.0f}</div>
            <div class="insight-desc">
                Combined likes + comments per post
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # Monthly projection
        monthly_leads = stats.estimated_leads * 6  # Assuming ~30 posts/month
        monthly_revenue = monthly_leads * offer_price
        st.markdown(f"""
        <div class="insight-card">
            <div class="insight-title">📅 Monthly Revenue Potential</div>
            <div class="insight-value">${monthly_revenue:,.0f}</div>
            <div class="insight-desc">
                Projected from ~{monthly_leads:,} leads/month<br/>
                Based on current engagement patterns
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Response time impact
        st.markdown(f"""
        <div class="insight-card">
            <div class="insight-title">⏱️ Response Time Impact</div>
            <div class="insight-value">78%</div>
            <div class="insight-desc">
                Leads contacted within 5 mins have 78% higher conversion<br/>
                <span style="color: #ff3b3b;">Manual responses can't match this speed</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


def render_recommendation():
    """Render the final recommendation section."""
    st.markdown("""
    <div class="recommendation-box">
        <div class="recommendation-title">
            ✅ AUDIT RECOMMENDATION
        </div>
        <div class="recommendation-text">
            <p><strong>Analysis Complete.</strong> This account shows significant untapped revenue potential in their comment engagement.</p>
            <p style="margin-top: 12px;">
                <strong>Recommended Solution:</strong> Automated DM system to instantly engage comment leads with personalized responses, 
                qualifying questions, and booking links. This captures prospects while intent is highest.
            </p>
            <p style="margin-top: 12px; color: #00d984;">
                ➜ Typical ROI: 5-10x within 60 days of implementation
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_empty_state():
    """Render the empty state when no audit has been run."""
    st.markdown("""
    <div class="empty-state">
        <div style="font-size: 4em; margin-bottom: 24px;">🔍</div>
        <h1>Instagram Revenue Auditor</h1>
        <p>
            Enter any public Instagram username to analyze their engagement patterns 
            and calculate potential revenue being lost from unaddressed comments.
        </p>
        <div style="margin-top: 32px; padding: 20px; background: #1a1a24; border-radius: 12px; text-align: left;">
            <p style="color: #8b8b9e; font-size: 0.9em; margin: 0;">
                <strong style="color: white;">How it works:</strong><br/><br/>
                1️⃣ Enter a username (coaches, creators, businesses)<br/>
                2️⃣ Set their typical high-ticket offer value<br/>
                3️⃣ Get instant leak analysis with revenue projections
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)


# --- MAIN APP ---

def main():
    # Sidebar
    with st.sidebar:
        st.markdown("""
        <div class="logo-container">
            <div>
                <div class="logo-text">WORKFIX</div>
                <div class="logo-subtitle">Revenue Auditor</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        target_user = st.text_input(
            "Target Username",
            placeholder="e.g. alexhormozi",
            help="Enter the Instagram username without @"
        )
        
        offer_val = st.number_input(
            "High-Ticket Offer Value (€)",
            value=3000,
            min_value=100,
            max_value=100000,
            step=500,
            help="The price of their main coaching/consulting offer"
        )
        
        num_posts = st.slider(
            "Posts to Analyze",
            min_value=3,
            max_value=12,
            value=5,
            help="More posts = more accurate but slower analysis"
        )
        
        st.markdown("<br/>", unsafe_allow_html=True)
        run_btn = st.button("🔍 RUN LIVE AUDIT", use_container_width=True)
        
        st.markdown("<br/>", unsafe_allow_html=True)
        st.markdown("""
        <div class="info-box">
            <strong>ℹ️ Note:</strong><br/>
            Scans the last {0} posts for engagement patterns and calculates 
            potential revenue leaks from unanswered comments.
        </div>
        """.format(num_posts), unsafe_allow_html=True)
        
        st.markdown("<br/>", unsafe_allow_html=True)
        st.markdown("""
        <div class="info-box warning">
            <strong>⚠️ Rate Limits:</strong><br/>
            Instagram may block requests from cloud IPs. 
            For best results, run locally with:
            <code style="display: block; margin-top: 8px; background: #12121a; padding: 8px; border-radius: 4px;">
            streamlit run app.py
            </code>
        </div>
        """, unsafe_allow_html=True)

    # Main content area
    if run_btn and target_user:
        # Clean username
        clean_username = target_user.strip().lstrip('@')
        
        with st.spinner(f"🔎 Analyzing @{clean_username}..."):
            profile_data, posts, stats = analyze_instagram(
                clean_username, 
                offer_val, 
                num_posts
            )

        if profile_data and stats:
            # Render all sections
            render_profile_header(profile_data)
            render_metric_cards(stats, num_posts)
            
            st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
            
            # Two-column layout for chart and table
            chart_col, table_col = st.columns([1.2, 0.8])
            
            with chart_col:
                render_engagement_chart(posts)
            
            with table_col:
                render_posts_table(posts)
            
            st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
            
            render_insights(stats, profile_data, offer_val)
            render_recommendation()
            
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
            st.warning("⚠️ This account has no recent posts to analyze.")
    
    else:
        render_empty_state()


if __name__ == "__main__":
    main()
