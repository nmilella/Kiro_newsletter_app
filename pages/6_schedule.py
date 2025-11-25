"""
Schedule configuration page for the Weekly Newsletter System.
Allows admins to configure automatic newsletter generation schedule.
"""

import streamlit as st
import logging
import sys
from pathlib import Path

# Add app directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.config_service import ConfigurationService
from app.services.scheduler_service import SchedulerService


logger = logging.getLogger(__name__)


def main():
    """Main schedule configuration page."""
    st.set_page_config(
        page_title="Schedule - Newsletter System",
        page_icon="📅",
        layout="wide"
    )
    
    # Page header
    st.markdown(
        '<div style="font-size: 2rem; color: #00008F; font-weight: bold; margin-bottom: 1rem;">📅 Schedule Configuration</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        "Configure when the newsletter should be automatically generated and distributed each week."
    )
    
    st.markdown("---")
    
    # Initialize services
    config_service = ConfigurationService()
    
    # Get current schedule configuration
    current_schedule = config_service.get_schedule()
    
    # Default values
    default_enabled = current_schedule['enabled'] if current_schedule else False
    default_day = current_schedule['day_of_week'] if current_schedule and current_schedule['day_of_week'] is not None else 0
    default_hour = current_schedule['hour'] if current_schedule and current_schedule['hour'] is not None else 9
    default_minute = current_schedule['minute'] if current_schedule and current_schedule['minute'] is not None else 0
    
    # Schedule Enable/Disable Toggle
    st.subheader("⏰ Automatic Generation")
    
    schedule_enabled = st.toggle(
        "Enable scheduled newsletter generation",
        value=default_enabled,
        help="When enabled, newsletters will be automatically generated at the configured time each week"
    )
    
    # Display current status
    if schedule_enabled:
        st.info("✅ Automatic newsletter generation is enabled")
    else:
        st.warning("⏸️ Automatic newsletter generation is disabled - newsletters will only be generated manually")
    
    st.markdown("---")
    
    # Schedule Configuration Section
    st.subheader("🗓️ Weekly Schedule")
    
    st.markdown("""
    Configure the day and time when newsletters should be automatically generated each week.
    """)
    
    # Day of week selector
    days_of_week = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]
    
    selected_day = st.selectbox(
        "Day of Week",
        options=list(range(7)),
        format_func=lambda x: days_of_week[x],
        index=default_day,
        help="Select the day of the week for automatic newsletter generation"
    )
    
    # Time picker
    col1, col2 = st.columns(2)
    
    with col1:
        selected_hour = st.number_input(
            "Hour (24-hour format)",
            min_value=0,
            max_value=23,
            value=default_hour,
            help="Select the hour in 24-hour format (0-23)"
        )
    
    with col2:
        selected_minute = st.number_input(
            "Minute",
            min_value=0,
            max_value=59,
            value=default_minute,
            help="Select the minute (0-59)"
        )
    
    # Display formatted time
    time_str = f"{selected_hour:02d}:{selected_minute:02d}"
    day_str = days_of_week[selected_day]
    
    st.info(f"📌 Newsletters will be generated every **{day_str}** at **{time_str}**")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Save button
    if st.button("💾 Save Schedule", type="primary", use_container_width=False):
        # Save schedule to database
        success = config_service.save_schedule(
            day_of_week=selected_day,
            hour=selected_hour,
            minute=selected_minute,
            enabled=schedule_enabled
        )
        
        if success:
            st.success("✅ Schedule saved successfully!")
            
            # Update scheduler service if schedule is enabled
            if schedule_enabled:
                try:
                    # Get scheduler service from session state or create new one
                    if 'scheduler' in st.session_state:
                        scheduler_service = st.session_state['scheduler']
                        scheduler_service.update_schedule(selected_day, selected_hour, selected_minute)
                        st.success("🔄 Scheduler updated with new schedule")
                    else:
                        st.info("ℹ️ Scheduler will be updated on next application restart")
                except Exception as e:
                    logger.error(f"Error updating scheduler: {str(e)}", exc_info=True)
                    st.warning("⚠️ Schedule saved but scheduler update failed. Please restart the application.")
            
            st.rerun()
        else:
            st.error("❌ Failed to save schedule")
    
    st.markdown("---")
    
    # Current Schedule Display
    if current_schedule:
        st.subheader("📋 Current Schedule")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            status_icon = "✅" if current_schedule['enabled'] else "⏸️"
            status_text = "Enabled" if current_schedule['enabled'] else "Disabled"
            st.metric("Status", f"{status_icon} {status_text}")
        
        with col2:
            if current_schedule['day_of_week'] is not None:
                day_name = days_of_week[current_schedule['day_of_week']]
                st.metric("Day", day_name)
            else:
                st.metric("Day", "Not configured")
        
        with col3:
            if current_schedule['hour'] is not None and current_schedule['minute'] is not None:
                time_display = f"{current_schedule['hour']:02d}:{current_schedule['minute']:02d}"
                st.metric("Time", time_display)
            else:
                st.metric("Time", "Not configured")
        
        if current_schedule['enabled'] and current_schedule['day_of_week'] is not None:
            st.success(f"🔔 Next generation scheduled for {days_of_week[current_schedule['day_of_week']]} at {current_schedule['hour']:02d}:{current_schedule['minute']:02d}")
    else:
        st.info("ℹ️ No schedule configured yet. Please configure a schedule above.")
    
    st.markdown("---")
    
    # Information section
    st.subheader("ℹ️ About Scheduling")
    
    with st.expander("How does automatic generation work?"):
        st.markdown("""
        **Automatic newsletter generation** allows the system to create and distribute newsletters without manual intervention.
        
        **When enabled:**
        - The system will automatically generate newsletters at the configured day and time each week
        - News articles will be fetched from enabled API sources
        - A PDF newsletter will be created with the latest articles
        - If automatic email sending is enabled, the newsletter will be sent to the mailing list
        - Generation status and timestamp will be logged
        
        **When disabled:**
        - Newsletters will only be generated when you manually click the "Generate Newsletter" button on the Dashboard
        - The configured schedule is saved but not active
        
        **Note:** You can enable or disable the schedule at any time without losing your configuration.
        """)
    
    with st.expander("Choosing the right schedule"):
        st.markdown("""
        **Best practices for scheduling:**
        
        **Day of week:**
        - **Monday morning**: Start the week with fresh news and insights
        - **Friday afternoon**: Weekly recap before the weekend
        - **Mid-week (Wednesday/Thursday)**: Keep employees informed during the work week
        
        **Time of day:**
        - **Early morning (7:00-9:00)**: Employees see the newsletter when they start work
        - **Lunch time (12:00-13:00)**: Catch employees during their break
        - **End of day (16:00-17:00)**: Provide reading material for the commute home
        
        **Considerations:**
        - Choose a time when your SMTP server is available and not overloaded
        - Consider your employees' work schedules and time zones
        - Avoid scheduling during known maintenance windows
        - Test the schedule with a small mailing list first
        
        **Tip:** You can always trigger manual generation from the Dashboard to test before enabling automatic scheduling.
        """)
    
    with st.expander("What happens during automatic generation?"):
        st.markdown("""
        **Automatic generation workflow:**
        
        1. **Scheduled trigger**: At the configured day and time, the scheduler triggers generation
        
        2. **News fetching**: The system queries all enabled news API sources with configured macro arguments
        
        3. **Article processing**: Articles are aggregated, deduplicated, classified by topic, and ranked by relevance
        
        4. **PDF creation**: A formatted PDF newsletter is generated with AXA Italy branding
        
        5. **Email distribution** (if enabled): The PDF is sent to all addresses in the mailing list
        
        6. **Logging**: Execution status, timestamp, and results are logged to the database
        
        **Monitoring:**
        - Check the Dashboard to see generation history and status
        - Review Docker logs for detailed execution information
        - Email delivery status is logged for each recipient
        
        **Error handling:**
        - If an API fails, the system continues with remaining APIs
        - If email delivery fails for one recipient, others still receive the newsletter
        - All errors are logged for troubleshooting
        """)
    
    with st.expander("Troubleshooting scheduling issues"):
        st.markdown("""
        **Common issues and solutions:**
        
        **Newsletter not generating at scheduled time:**
        - Verify that "Enable scheduled newsletter generation" is toggled ON
        - Check that the Docker container is running at the scheduled time
        - Review Docker logs for error messages
        - Ensure the system clock is correct (scheduling uses server time)
        
        **Missed schedules:**
        - If the container is stopped during the scheduled time, generation will be missed
        - Consider using Docker restart policies to ensure the container stays running
        - Check system resources (CPU, memory) to ensure the container isn't being killed
        
        **Schedule not updating:**
        - Click the "💾 Save Schedule" button after making changes
        - Restart the application if the scheduler doesn't update automatically
        - Check database permissions to ensure schedule can be saved
        
        **Wrong time zone:**
        - The system uses the server's local time zone
        - Verify the Docker container's time zone matches your expectations
        - You can set the TZ environment variable in docker-compose.yml
        
        **Still having issues?**
        - Check the Dashboard for generation history and error messages
        - Review Docker logs: `docker-compose logs -f`
        - Test manual generation first to isolate scheduling issues
        - Verify all prerequisites (API keys, SMTP config, mailing list) are configured
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        <small>💡 Tip: Test your configuration with manual generation on the Dashboard before enabling automatic scheduling.</small>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
