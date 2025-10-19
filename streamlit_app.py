"""
Smart Doc Checker Agent - Main Streamlit Application
Entry point for the document conflict detection system
"""

import streamlit as st
import sys
import os
from pathlib import Path

# Add src directory to Python path
current_dir = Path(__file__).parent
src_dir = current_dir / "src"
sys.path.insert(0, str(src_dir))

# Import custom modules
from src.document_processor import DocumentProcessor
from src.llm_analyser import EnhancedConflictAnalyzer
from pathway_monitor import PathwayMonitor

# Import UI components
from components.file_uploader import FileUploaderComponent
from components.conflict_display import ConflictDisplayComponent
from components.report_generator import ReportGeneratorComponent

# Import configuration
from config.settings import AppSettings

# Page configuration
st.set_page_config(
    page_title="Smart Doc Checker Agent",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/your-repo/smart-doc-checker',
        'Report a bug': 'https://github.com/your-repo/smart-doc-checker/issues',
        'About': "Smart Doc Checker Agent - AI-powered document conflict detection"
    }
)

# Initialize session state
def initialize_session_state():
    """Initialize Streamlit session state variables"""
    if 'uploaded_files' not in st.session_state:
        st.session_state.uploaded_files = []
    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = None
    if 'usage_stats' not in st.session_state:
        st.session_state.usage_stats = {
            'docs_analyzed': 0,
            'reports_generated': 0,
            'total_conflicts_found': 0
        }
    if 'pathway_status' not in st.session_state:
        st.session_state.pathway_status = {'connected': False, 'last_update': None}
    if 'app_settings' not in st.session_state:
        st.session_state.app_settings = AppSettings()
    
    # Always ensure the API key is set (in case it gets reset)
    st.session_state.app_settings.GEMINI_API_KEY = "AIzaSyBBJ5gMwH0AsuBN92G5i35-zoSEwVq5pWY"

def get_app_components():
    """Initialize and cache application components"""
    components = {
        'document_processor': DocumentProcessor(),
        'llm_analyzer': EnhancedConflictAnalyzer(),
        'pathway_monitor': PathwayMonitor(),
        'file_uploader': FileUploaderComponent(),
        'conflict_display': ConflictDisplayComponent(),
        'report_generator': ReportGeneratorComponent()
    }
    return components

def main():
    """Main application function"""
    
    # Initialize session state FIRST
    initialize_session_state()
    
    # Get cached components AFTER session state is initialized
    components = get_app_components()
    
    # Enhanced app header with better styling
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0; margin-bottom: 2rem;">
        <h1 style="color: #1f77b4; margin-bottom: 0.5rem;">🔍 Smart Doc Checker Agent</h1>
        <p style="font-size: 1.2rem; color: #666; margin-bottom: 1rem;">AI-powered document conflict detection and analysis</p>
        <div style="background: linear-gradient(90deg, #1f77b4, #ff7f0e); height: 3px; width: 200px; margin: 0 auto; border-radius: 2px;"></div>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick stats bar
    if st.session_state.usage_stats['docs_analyzed'] > 0:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📄 Documents Analyzed", st.session_state.usage_stats['docs_analyzed'])
        with col2:
            st.metric("⚠️ Conflicts Found", st.session_state.usage_stats['total_conflicts_found'])
        with col3:
            st.metric("📊 Reports Generated", st.session_state.usage_stats['reports_generated'])
        with col4:
            st.metric("⚡ Sessions", "1")
        st.markdown("---")
    
    # Enhanced sidebar with better organization
    with st.sidebar:
        # Sidebar header
        st.markdown("""
        <div style="text-align: center; padding: 1rem 0; margin-bottom: 1rem; background: #f0f2f6; border-radius: 10px;">
            <h3 style="margin: 0; color: #1f77b4;">⚙️ Control Panel</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # API Configuration Section with improved styling
        with st.expander("🔑 API Configuration", expanded=True):
            # Check if API keys are configured
            api_validations = st.session_state.app_settings.validate_api_keys()
            
            # Show API status with better formatting
            st.markdown("**Service Status:**")
            for service, is_valid in api_validations.items():
                status = "🟢 Connected" if is_valid else "🔴 Not configured"
                st.markdown(f"• **{service.title()}**: {status}")
            
            if api_validations.get('gemini', False):
                st.success("🤖 **AI Analysis Ready!**")
            else:
                st.error("⚠️ **Gemini API Required**")
                st.info("Configure your Gemini API key in the secrets.toml file to enable AI analysis.")
        
        # Usage statistics
        with st.expander("📊 Usage Statistics", expanded=False):
            st.markdown("**Session Statistics:**")
            st.metric("Documents Analyzed", st.session_state.usage_stats['docs_analyzed'])
            st.metric("Conflicts Found", st.session_state.usage_stats['total_conflicts_found'])
            st.metric("Reports Generated", st.session_state.usage_stats['reports_generated'])
        
        # System monitoring
        with st.expander("🔍 System Monitor", expanded=False):
            components['pathway_monitor'].render_monitor_status()
        
        # Quick actions
        st.markdown("---")
        st.markdown("**🚀 Quick Actions**")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Refresh", use_container_width=True):
                st.rerun()
        with col2:
            if st.button("🗑️ Clear All", use_container_width=True):
                st.session_state.analysis_results = None
                st.session_state.uploaded_files = []
                st.rerun()
    
    # Main content area with improved layout
    # Create tabs for better organization
    tab1, tab2, tab3 = st.tabs(["📁 Upload & Analyze", "📊 Results & Conflicts", "📄 Reports"])
    
    with tab1:
        # Upload and analysis section
        col1, col2 = st.columns([3, 2])
        
        with col1:
            # File upload section with enhanced styling
            uploaded_files = components['file_uploader'].render()
        
        with col2:
            if uploaded_files:
                # Analysis configuration panel
                st.markdown("#### 🔧 Analysis Configuration")
                
                with st.container():
                    selected_model = st.selectbox(
                        "🤖 AI Model",
                        ["gemini-2.5-flash", "gemini-pro"],
                        help="Choose the AI model for document analysis",
                        key="model_selector"
                    )
                    
                    analysis_type = st.radio(
                        "📈 Analysis Depth",
                        ["Quick Scan", "Comprehensive Analysis"],
                        help="Quick scan for obvious conflicts, comprehensive for detailed analysis",
                        key="analysis_type_selector"
                    )
                    
                    # Analysis button with better styling
                    st.markdown("---")
                    if st.button("🔍 **Start Analysis**", type="primary", use_container_width=True):
                        analyze_documents(uploaded_files, selected_model, analysis_type.lower(), components)
            else:
                # Helpful getting started guide
                st.markdown("""
                #### 🚀 Getting Started
                
                1. **Upload Documents** 📁  
                   Upload 2-3 related documents (contracts, policies, etc.)
                
                2. **Configure Analysis** ⚙️  
                   Choose your AI model and analysis depth
                
                3. **Analyze & Review** 🔍  
                   Let AI detect conflicts and generate insights
                
                4. **Generate Reports** 📊  
                   Export detailed reports and recommendations
                """)
    
    with tab2:
        # Results display section with enhanced layout
        if st.session_state.analysis_results and 'conflicts' in st.session_state.analysis_results:
            components['conflict_display'].render(st.session_state.analysis_results)
        else:
            st.info("🔍 **No analysis results yet**\n\nUpload documents in the 'Upload & Analyze' tab to get started.")
    
    with tab3:
        # Report generation section
        if st.session_state.analysis_results and st.session_state.analysis_results.get('conflicts'):
            components['report_generator'].render(st.session_state.analysis_results)
        else:
            st.info("📄 **Reports will appear here**\n\nComplete document analysis first to generate reports.")

def analyze_documents(uploaded_files, selected_model, analysis_type, components):
    """Process uploaded documents and detect conflicts"""
    
    # Check if API keys are configured
    api_validations = st.session_state.app_settings.validate_api_keys()
    
    if not api_validations.get('gemini', False):
        st.error("❌ **Gemini API key not configured!**")
        st.info("👈 Configure your API key in the secrets.toml file to enable AI analysis.")
        return
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Process uploaded files
        status_text.text("📄 Extracting text from documents...")
        progress_bar.progress(20)
        
        documents = components['document_processor'].process_uploaded_files(uploaded_files)
        
        # Step 2: Prepare analysis
        status_text.text("🔧 Preparing analysis...")
        progress_bar.progress(35)
        
        analysis_cost = 0.0  # No billing tracking
        
        # Step 3: LLM Analysis
        status_text.text(f"🤖 Analyzing with {selected_model.upper()}...")
        progress_bar.progress(60)
        
        conflicts = components['llm_analyzer'].analyze_documents_for_conflicts(
            documents, 
            model=selected_model,
            analysis_type=analysis_type
        )
        
        # Step 4: Generate summary
        status_text.text("📊 Generating insights...")
        progress_bar.progress(85)
        
        analysis_summary = components['llm_analyzer'].get_analysis_summary(conflicts)
        
        # Step 5: Update results
        status_text.text("✅ Analysis complete!")
        progress_bar.progress(100)
        
        # Store results
        st.session_state.analysis_results = {
            'documents': documents,
            'conflicts': conflicts,
            'analysis_cost': analysis_cost,
            'selected_model': selected_model,
            'analysis_type': analysis_type,
            'analysis_summary': analysis_summary,
            'timestamp': components['document_processor'].get_current_timestamp()
        }
        
        # Update usage stats
        st.session_state.usage_stats['docs_analyzed'] += len(uploaded_files)
        st.session_state.usage_stats['total_conflicts_found'] += len(conflicts)
        
        # Clear progress
        progress_bar.empty()
        status_text.empty()
        
        # Enhanced success message with better layout
        st.markdown("---")
        st.success("🎉 **Analysis Complete!**")
        
        # Results summary in columns
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📄 Documents", len(uploaded_files))
        with col2:
            st.metric("⚠️ Conflicts", len(conflicts))
        with col3:
            st.metric("🤖 Model", selected_model.replace('-', ' ').title())
        with col4:
            st.metric("⚡ Status", "Complete")
        
        # Show top recommendations with better formatting
        if analysis_summary.get('recommendations'):
            st.markdown("#### 🎯 Key Recommendations")
            for i, rec in enumerate(analysis_summary['recommendations'][:3], 1):
                st.markdown(f"**{i}.** {rec}")
        
        # Encourage users to check other tabs
        st.info("💡 **Next Steps:** Check the 'Results & Conflicts' and 'Reports' tabs for detailed analysis!")
                
    except Exception as e:
        progress_bar.empty()
        status_text.empty()
        st.error(f"❌ Analysis failed: {str(e)}")
        st.error("Please check your API keys and try again.")

if __name__ == "__main__":
    main()