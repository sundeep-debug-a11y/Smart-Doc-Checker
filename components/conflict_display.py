"""
Conflict Display Component for Streamlit
Displays document conflicts and analysis results
"""

import streamlit as st
from typing import Dict, Any, List, Optional
import pandas as pd
from datetime import datetime
import json


class ConflictDisplayComponent:
    """Component for displaying document conflicts and analysis results."""
    
    def __init__(self):
        """Initialize the conflict display component."""
        self.conflicts = []
        self.current_analysis = None
    
    def render(self, analysis_results: Dict[str, Any]):
        """
        Main render method for displaying analysis results.
        
        Args:
            analysis_results: Complete analysis results dictionary
        """
        if not analysis_results:
            st.info("No analysis results to display")
            return
        
        conflicts = analysis_results.get('conflicts', [])
        analysis_summary = analysis_results.get('analysis_summary', {})
        
        # Render analysis summary
        if analysis_summary:
            self.render_analysis_summary(analysis_summary)
        
        # Render conflicts
        self.render_conflicts(conflicts)
        
        # Render conflict types chart
        if conflicts:
            self.render_conflict_types_chart(conflicts)
        
        # Render recommendations
        self.render_recommendations(conflicts)
        
        # Render export options
        self.render_export_options(conflicts)
    
    def render_conflicts(self, conflicts: List[Dict[str, Any]]):
        """
        Render conflicts in the main display area.
        
        Args:
            conflicts: List of conflict dictionaries
        """
        if not conflicts:
            st.info("🎉 No conflicts detected in the analyzed documents!")
            return
        
        st.subheader(f"⚠️ {len(conflicts)} Conflict(s) Detected")
        
        for i, conflict in enumerate(conflicts, 1):
            with st.expander(f"Conflict #{i}: {conflict.get('type', 'Unknown')}", expanded=i==1):
                self._render_single_conflict(conflict)
    
    def _render_single_conflict(self, conflict: Dict[str, Any]):
        """Render a single conflict with details."""
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write("**Description:**")
            st.write(conflict.get('description', 'No description available'))
            
            if conflict.get('details'):
                st.write("**Details:**")
                st.write(conflict['details'])
            
            if conflict.get('affected_sections'):
                st.write("**Affected Sections:**")
                for section in conflict['affected_sections']:
                    st.write(f"- {section}")
        
        with col2:
            # Display conflict metadata
            st.write("**Conflict Info:**")
            st.write(f"Type: {conflict.get('type', 'Unknown')}")
            st.write(f"Severity: {conflict.get('severity', 'Medium')}")
            
            if conflict.get('confidence'):
                st.metric("Confidence", f"{conflict['confidence']:.1%}")
            
            if conflict.get('source_documents'):
                st.write("**Source Documents:**")
                for doc in conflict['source_documents']:
                    st.write(f"📄 {doc}")
    
    def render_analysis_summary(self, analysis: Dict[str, Any]):
        """
        Render analysis summary with statistics.
        
        Args:
            analysis: Analysis results dictionary
        """
        if not analysis:
            return
        
        st.markdown("#### 📊 Analysis Summary")
        st.markdown("---")
        
        # Create metrics with improved styling
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "📄 Total Documents", 
                analysis.get('total_documents', 0),
                help="Number of documents processed"
            )
        
        with col2:
            conflicts_count = analysis.get('total_conflicts', 0)
            st.metric(
                "⚠️ Conflicts Found", 
                conflicts_count,
                delta=f"{conflicts_count} issues" if conflicts_count > 0 else "Clean",
                delta_color="inverse" if conflicts_count > 0 else "normal"
            )
        
        with col3:
            processing_time = analysis.get('processing_time', 0)
            st.metric(
                "⏱️ Processing Time", 
                f"{processing_time:.2f}s",
                help="Total analysis duration"
            )
        
        with col4:
            confidence = analysis.get('average_confidence', 0)
            st.metric(
                "🎯 Avg Confidence", 
                f"{confidence:.1%}" if confidence else "N/A",
                help="Average confidence score across all analyses"
            )
        
        st.markdown("---")
    
    def render_conflict_types_chart(self, conflicts: List[Dict[str, Any]]):
        """Render a chart showing conflict types distribution."""
        if not conflicts:
            return
        
        # Count conflict types
        type_counts = {}
        for conflict in conflicts:
            conflict_type = conflict.get('type', 'Unknown')
            type_counts[conflict_type] = type_counts.get(conflict_type, 0) + 1
        
        if type_counts:
            st.markdown("#### 📈 Conflict Types Distribution")
            
            # Create DataFrame for chart with proper data validation
            df = pd.DataFrame(list(type_counts.items()), columns=['Type', 'Count'])
            
            # Ensure we have valid data
            if not df.empty and df['Count'].sum() > 0:
                # Use columns for better layout
                chart_col, stats_col = st.columns([2, 1])
                
                with chart_col:
                    # Display as bar chart with proper configuration
                    # Use Streamlit's native chart to avoid Vega-Lite version issues
                    chart_data = df.set_index('Type')
                    st.bar_chart(chart_data, height=300, use_container_width=True)
                
                with stats_col:
                    st.markdown("**Summary:**")
                    total_conflicts = df['Count'].sum()
                    st.metric("Total Conflicts", total_conflicts)
                    
                    st.markdown("**Breakdown:**")
                    for _, row in df.iterrows():
                        percentage = (row['Count'] / total_conflicts) * 100
                        st.write(f"• {row['Type']}: {row['Count']} ({percentage:.1f}%)")
            else:
                st.info("No conflict type data available for visualization")
    
    def render_recommendations(self, conflicts: List[Dict[str, Any]]):
        """Render recommendations based on detected conflicts."""
        if not conflicts:
            return
        
        st.markdown("#### 💡 Recommendations")
        
        # Generate recommendations based on conflict types
        recommendations = self._generate_recommendations(conflicts)
        
        # Display recommendations in a more organized way
        rec_container = st.container()
        with rec_container:
            for i, rec in enumerate(recommendations, 1):
                st.markdown(f"**{i}.** {rec}")
        
        # Add action buttons
        if len(recommendations) > 0:
            st.markdown("---")
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("📝 Export Recommendations", use_container_width=True):
                    rec_text = "\n".join([f"{i}. {rec}" for i, rec in enumerate(recommendations, 1)])
                    st.download_button(
                        "Download Recommendations",
                        rec_text,
                        file_name=f"recommendations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                        mime="text/plain"
                    )
            
            with col2:
                if st.button("📊 Generate Action Plan", use_container_width=True):
                    st.info("🚀 Action plan feature coming soon!")
    
    def _generate_recommendations(self, conflicts: List[Dict[str, Any]]) -> List[str]:
        """Generate recommendations based on conflicts."""
        recommendations = []
        conflict_types = [c.get('type', '').lower() for c in conflicts]
        
        if any('pricing' in ct for ct in conflict_types):
            recommendations.append("Review pricing structures across all documents to ensure consistency")
        
        if any('term' in ct for ct in conflict_types):
            recommendations.append("Standardize contract terms and conditions")
        
        if any('date' in ct or 'deadline' in ct for ct in conflict_types):
            recommendations.append("Verify all dates and deadlines for accuracy")
        
        if any('contact' in ct or 'information' in ct for ct in conflict_types):
            recommendations.append("Update contact information to match latest records")
        
        if len(conflicts) > 5:
            recommendations.append("Consider consolidating documents to reduce conflicts")
        
        # Default recommendation
        if not recommendations:
            recommendations.append("Review all highlighted conflicts and resolve inconsistencies")
        
        return recommendations
    
    def render_export_options(self, conflicts: List[Dict[str, Any]]):
        """Render export options for conflicts."""
        if not conflicts:
            return
        
        st.markdown("#### 📤 Export Options")
        
        # Create tabs for different export options
        export_tab1, export_tab2 = st.tabs(["📝 Text Export", "📊 Data Export"])
        
        with export_tab1:
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("📋 Generate Summary", use_container_width=True):
                    # Generate text summary
                    summary = self._generate_text_summary(conflicts)
                    st.text_area("Conflict Summary (Copy this text):", summary, height=200)
                    st.success("✅ Summary generated! Copy the text above.")
            
            with col2:
                # Direct download button
                summary = self._generate_text_summary(conflicts)
                st.download_button(
                    label="📥 Text Report",
                    data=summary,
                    file_name=f"conflict_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                    use_container_width=True,
                    help="Download conflict summary as text file"
                )
        
        with export_tab2:
            col1, col2 = st.columns(2)
            
            with col1:
                # Generate downloadable CSV report
                report_data = self._generate_report_data(conflicts)
                st.download_button(
                    label="📊 CSV Report",
                    data=report_data,
                    file_name=f"conflict_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True,
                    help="Download conflicts as CSV spreadsheet"
                )
            
            with col2:
                # JSON export option
                json_data = json.dumps(conflicts, indent=2, default=str)
                st.download_button(
                    label="📊 JSON Data",
                    data=json_data,
                    file_name=f"conflicts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json",
                    use_container_width=True,
                    help="Download conflicts as JSON data"
                )
    
    def _generate_text_summary(self, conflicts: List[Dict[str, Any]]) -> str:
        """Generate a text summary of conflicts."""
        summary = f"CONFLICT ANALYSIS REPORT\n"
        summary += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        summary += f"Total Conflicts: {len(conflicts)}\n\n"
        
        for i, conflict in enumerate(conflicts, 1):
            summary += f"CONFLICT #{i}\n"
            summary += f"Type: {conflict.get('type', 'Unknown')}\n"
            summary += f"Severity: {conflict.get('severity', 'Medium')}\n"
            summary += f"Description: {conflict.get('description', 'N/A')}\n"
            if conflict.get('details'):
                summary += f"Details: {conflict['details']}\n"
            summary += "\n"
        
        return summary
    
    def _generate_report_data(self, conflicts: List[Dict[str, Any]]) -> str:
        """Generate CSV report data."""
        # Convert conflicts to DataFrame
        df_data = []
        for i, conflict in enumerate(conflicts, 1):
            df_data.append({
                'Conflict_ID': i,
                'Type': conflict.get('type', 'Unknown'),
                'Severity': conflict.get('severity', 'Medium'),
                'Description': conflict.get('description', ''),
                'Confidence': conflict.get('confidence', ''),
                'Source_Documents': ', '.join(conflict.get('source_documents', []))
            })
        
        df = pd.DataFrame(df_data)
        return df.to_csv(index=False)
