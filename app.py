import pandas as pd 
import streamlit as st 
import altair as alt 

@st.cache_data
def load_data():
    df = pd.read_csv("nigeria_messy_sales_dataset.csv")

    # cleaning the Customer name column

    df['Customer Name'] = df['Customer Name'].fillna('Unknown')
    df['Customer Name'] = df['Customer Name'].replace('', 'Unknown')
    df['Customer Name'] = df['Customer Name'].str.title()
    df['Customer Name'] = df['Customer Name'].str.strip()

    # Cleaning the State column

    df['State'] = df['State'].fillna('Unknown')
    df['State'] = df['State'].replace('', 'Unknown')
    df['State'] = df['State'].str.title()
    df['State'] = df['State'].str.strip()

    # Cleaning the product table

    df['Product'] = df['Product'].fillna('unknown')
    df['Product'] = df['Product'].replace('', 'unknown')
    df['Product'] = df['Product'].str.title()
    df['Product'] = df['Product'].str.strip()

    # Cleaning the unit sold columns

    df['Units Sold'] = df['Units Sold'].fillna(0)
    df['Units Sold'] = df['Units Sold'].astype(int)

    # Cleanig the unit price column

    df['Unit Price'] = df['Unit Price'].fillna(0)
    df['Unit Price'] = df['Unit Price'].astype(float)

    # Cleaning the tota sales column

    df['Total Sale'] = df['Total Sale'].fillna(0)
    df['Total Sale'] = df['Total Sale'].astype(float)

    missing_total_sale_mask = (df['Total Sale'] == 0) | df['Total Sale'].isnull()
    df.loc[missing_total_sale_mask, 'Total Sale'] = df.loc[missing_total_sale_mask, 'Units Sold'] * df.loc[missing_total_sale_mask, 'Unit Price']

    # Cleaning Date column
    df['Sale Date'] = pd.to_datetime(df['Sale Date'], errors='coerce')

    # cleaning the sales channel column

    df['Sales Channel'] = df['Sales Channel'].fillna('Unknown')
    df['Sales Channel'] = df['Sales Channel'].replace('', 'Unknown')
    df['Sales Channel'] = df['Sales Channel'].str.title()
    df['Sales Channel'] = df['Sales Channel'].str.strip()

    # Cleaning the ordere id column

    df['Order ID'] = df['Order ID'].fillna('Unknown')

    
    st.title("Nigeria Electronic Sales Analysis")
    st.write(df)
    return df

try:
    df = load_data()

    # SECTION 2 (FILTER SECTION)
    if not df.empty:
        # --- Sidebar for Filters ---
        st.sidebar.header("Filter Data")

        # Multiselect filter for State
        selected_states = st.sidebar.multiselect(
            "Select State(s)",
            options=sorted(df['State'].unique()),
            default=sorted(df['State'].unique())
        )

        # Multiselect filter for Product
        selected_products = st.sidebar.multiselect(
            "Select Product(s)",
            options=sorted(df['Product'].unique()),
            default=sorted(df['Product'].unique())
        )
        
        # Multiselect filter for Sales Channel
        selected_channels = st.sidebar.multiselect(
            "Select Sales Channel(s)",
            options=sorted(df['Sales Channel'].unique()),
            default=sorted(df['Sales Channel'].unique())
        )
        
        # Date range filter using a date input
        st.sidebar.subheader("Filter by Date Range")
        
        # Drop rows with NaT values before finding min/max dates
        valid_dates = df['Sale Date'].dropna()
        min_date = valid_dates.min().date() if not valid_dates.empty else None
        max_date = valid_dates.max().date() if not valid_dates.empty else None
        
        if min_date and max_date:
            start_date, end_date = st.sidebar.date_input(
                "Select a date range:",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date
            )
        else:
            start_date, end_date = None, None
            st.sidebar.info("No valid dates found in the data.")
            
        # Units Sold range filter using a slider
        st.sidebar.subheader("Filter by Units Sold")
        min_units = int(df['Units Sold'].min())
        max_units = int(df['Units Sold'].max())
        selected_units_range = st.sidebar.slider(
            "Select a range for Units Sold",
            min_value=min_units,
            max_value=max_units,
            value=(min_units, max_units)
        )

        # Total Sale range filter using a slider
        st.sidebar.subheader("Filter by Total Sale")
        min_sale = float(df['Total Sale'].min())
        max_sale = float(df['Total Sale'].max())
        selected_sales_range = st.sidebar.slider(
            "Select a range for Total Sale",
            min_value=min_sale,
            max_value=max_sale,
            value=(min_sale, max_sale)
        )

        # Apply the filters to the DataFrame
        filtered_df = df[
            df['State'].isin(selected_states) &
            df['Product'].isin(selected_products) &
            df['Sales Channel'].isin(selected_channels)
        ]
        
        # Apply numerical and date filters
        if start_date and end_date:
            filtered_df = filtered_df[
                (filtered_df['Sale Date'].dt.date >= start_date) &
                (filtered_df['Sale Date'].dt.date <= end_date)
            ]
            
        filtered_df = filtered_df[
            (filtered_df['Units Sold'] >= selected_units_range[0]) &
            (filtered_df['Units Sold'] <= selected_units_range[1])
        ]
        
        filtered_df = filtered_df[
            (filtered_df['Total Sale'] >= selected_sales_range[0]) &
            (filtered_df['Total Sale'] <= selected_sales_range[1])
        ]

        # --- Main Content Area ---
        #st.header("Filtered Sales Data")

        # Display the filtered DataFrame
        #if not filtered_df.empty:
            #st.dataframe(filtered_df)

        # Section 3 (KPI Overview)
        def show_kpi_overview(filtered_df):
            st.header("KPI Overview")
    
            # Create 6 columns for KPIs (now we have 6 KPIs)
            col1, col2, col3, col4, col5 = st.columns(5)
            
            # KPI 1: Total Sales Revenue
            total_revenue = filtered_df['Total Sale'].sum()
            with col1:
                st.metric(
                    label="Total Revenue",
                    value=f"₦{total_revenue:,.0f}",
                    delta=f"{len(filtered_df)} transactions"
                )
    
            # KPI 2: Total Units Sold
            total_units = filtered_df['Units Sold'].sum()
            with col2:
                st.metric(
                    label="Total Units Sold",
                    value=f"{total_units:,}",
                    delta=f"Avg: {total_units/len(filtered_df) if len(filtered_df) > 0 else 0:.1f} per sale"
                )
                
            # KPI 3: Average Sale Value
            avg_sale = filtered_df['Total Sale'].mean() if len(filtered_df) > 0 else 0
            with col3:
                st.metric(
                    label="Average Sale Value",
                    value=f"₦{avg_sale:,.0f}",
                    delta=f"Max: ₦{filtered_df['Total Sale'].max():,.0f}"
                )
    
            # KPI 4: Number of States/Products
            unique_states = filtered_df['State'].nunique()
            unique_products = filtered_df['Product'].nunique()
            with col4:
                st.metric(
                    label="Coverage",
                    value=f"{unique_states} States",
                    delta=f"{unique_products} Products"
                )
                
            # KPI 5: Sales Per Day
            # Calculate number of unique days in the filtered data
            valid_dates = filtered_df['Sale Date'].dropna()
            unique_days = valid_dates.dt.date.nunique() if len(valid_dates) > 0 else 1
            sales_per_day = total_revenue / unique_days if unique_days > 0 else 0
            with col5:
                st.metric(
                    label="Sales Per Day",
                    value=f"₦{sales_per_day:,.0f}",
                    delta=f"Over {unique_days} days"
                )

        # Call the KPI function
        if not filtered_df.empty:
            show_kpi_overview(filtered_df)
        else:
            st.warning("No data available for KPIs. Please adjust your filters.")


        # Section 4 (Research question Analysis)
        st.header("🔍 Research Question Analysis")
        st.subheader("1. Which Nigerian State Generates the Highest Revenue?")

        # Calculate revenue by state
        state_revenue = filtered_df.groupby('State')['Total Sale'].sum().sort_values(ascending=False).reset_index()

        # Answer the research question
        top_state = state_revenue.iloc[0]['State']
        top_revenue = state_revenue.iloc[0]['Total Sale']
        st.success(f"**Answer: {top_state}** generates the highest revenue with ₦{top_revenue:,.0f}")
        # Visualization using Altair
        chart_1 = alt.Chart(state_revenue).mark_bar(
            color='steelblue',
            cornerRadiusTopLeft=5,
            cornerRadiusTopRight=5
        ).encode(
            x=alt.X('Total Sale:Q', 
                    title='Total Revenue (₦)', 
                    axis=alt.Axis(format=',.0s')),
            y=alt.Y('State:N', 
                    sort='-x', 
                    title='Nigerian States'),
            tooltip=[
                alt.Tooltip('State:N', title='State'),
                alt.Tooltip('Total Sale:Q', format=',.0f', title='Revenue (₦)')
            ]
        ).properties(
            width=600,
            height=400,
            title='Revenue by Nigerian States'
        )

        st.altair_chart(chart_1, use_container_width=True)

        # Display the data table
        st.subheader("Complete State Revenue Rankings")
        state_revenue_display = state_revenue.copy()
        state_revenue_display['Rank'] = range(1, len(state_revenue_display) + 1)
        state_revenue_display['Revenue (₦)'] = state_revenue_display['Total Sale'].apply(lambda x: f"₦{x:,.0f}")
        st.dataframe(state_revenue_display[['Rank', 'State', 'Revenue (₦)']], use_container_width=True)

        # Research Question: What is the most profitable product category?
        #st.header("🔍 Research Question Analysis")
        st.subheader("2. What is the Most Profitable Product Category?")

        # Calculate revenue by product
        product_revenue = filtered_df.groupby('Product')['Total Sale'].sum().sort_values(ascending=False).reset_index()

        # Answer the research question
        top_product = product_revenue.iloc[0]['Product']
        top_product_revenue = product_revenue.iloc[0]['Total Sale']
        st.success(f"**Answer: {top_product}** is the most profitable with ₦{top_product_revenue:,.0f}")

        # Visualization
        chart_2 = alt.Chart(product_revenue).mark_bar(
            color='darkblue',
            cornerRadiusTopLeft=5,
            cornerRadiusTopRight=5
        ).encode(
            x=alt.X('Total Sale:Q', title='Total Revenue (₦)', axis=alt.Axis(format=',.0s')),
            y=alt.Y('Product:N', sort='-x', title='Product Category'),
            tooltip=[
                    alt.Tooltip('Product:N', title='Product'),
                    alt.Tooltip('Total Sale:Q', format=',.0f', title='Revenue (₦)')
            ]
        ).properties(
            width=600,
            height=400,
            title='Revenue by Product Category'
        )

        st.altair_chart(chart_2, use_container_width=True)

        # Display rankings
        st.dataframe(product_revenue.rename(columns={'Product': 'Product Category', 'Total Sale': 'Revenue (₦)'}))

        st.subheader("3. Which Sales Channel is Most Effective for Revenue Generation?")

        # Calculate revenue by sales channel
        channel_revenue = filtered_df.groupby('Sales Channel')['Total Sale'].sum().sort_values(ascending=False).reset_index()

        top_channel = channel_revenue.iloc[0]['Sales Channel']
        top_channel_revenue = channel_revenue.iloc[0]['Total Sale']
        st.success(f"**Answer: {top_channel}** is the most effective with ₦{top_channel_revenue:,.0f}")

        # Visualization: Pie chart
        chart_3 = alt.Chart(channel_revenue).mark_arc().encode(
            theta=alt.Theta('Total Sale:Q'),
            color=alt.Color('Sales Channel:N', scale=alt.Scale(scheme='viridis')),
            tooltip=[
                alt.Tooltip('Sales Channel:N', title='Sales Channel'),
                alt.Tooltip('Total Sale:Q', format=',.0f', title='Revenue (₦)')
            ]
        ).properties(
            width=400,
            height=400,
            title='Revenue Distribution by Sales Channel'
        )

        st.altair_chart(chart_3, use_container_width=True)

        # Display rankings
        st.dataframe(channel_revenue.rename(columns={'Sales Channel': 'Sales Channel', 'Total Sale': 'Revenue (₦)'}))

        #st.header("🔍 Research Question Analysis")
        st.subheader(" 4. What are the Seasonal Sales Trends Throughout the Year?")

        # Extract month from date and calculate monthly sales
        filtered_df['Month'] = filtered_df['Sale Date'].dt.month
        filtered_df['Month_Name'] = filtered_df['Sale Date'].dt.month_name()
        monthly_sales = filtered_df.groupby(['Month', 'Month_Name'])['Total Sale'].sum().reset_index()
        monthly_sales = monthly_sales.sort_values('Month')

        # Answer the research question
        peak_month = monthly_sales.loc[monthly_sales['Total Sale'].idxmax(), 'Month_Name']
        peak_revenue = monthly_sales['Total Sale'].max()
        st.success(f"**Answer: {peak_month}** shows the highest sales with ₦{peak_revenue:,.0f}")

        # Visualization: Line chart for seasonal trends
        chart_4 = alt.Chart(monthly_sales).mark_line(
            point=True,
            color='blue',
            strokeWidth=3
        ).encode(
            x=alt.X('Month_Name:O', 
                title='Month',
                sort=['January', 'February', 'March', 'April', 'May', 'June',
                    'July', 'August', 'September', 'October', 'November', 'December']),
            y=alt.Y('Total Sale:Q', title='Total Sales (₦)', axis=alt.Axis(format=',.0s')),
            tooltip=[
                alt.Tooltip('Month_Name:O', title='Month'),
                alt.Tooltip('Total Sale:Q', format=',.0f', title='Sales (₦)')
            ]
        ).properties(
            width=700,
            height=400,
            title='Seasonal Sales Trends Throughout the Year'
        )

        st.altair_chart(chart_4, use_container_width=True)

        # Display monthly data
        st.subheader("Monthly Sales Summary")
        monthly_display = monthly_sales[['Month_Name', 'Total Sale']].copy()
        monthly_display['Sales (₦)'] = monthly_display['Total Sale'].apply(lambda x: f"₦{x:,.0f}")
        st.dataframe(monthly_display[['Month_Name', 'Sales (₦)']].rename(columns={'Month_Name': 'Month'}))

        st.subheader("5. How do Sales Compare Between Northern and Southern Nigeria?")

        # Define Northern and Southern states
        northern_states = ['Kano', 'Kaduna', 'Katsina', 'Bauchi', 'Borno', 'Yobe', 'Adamawa', 'Taraba', 
                        'Gombe', 'Plateau', 'Nasarawa', 'Benue', 'Kwara', 'Niger', 'Kebbi', 'Sokoto', 'Zamfara', 'Jigawa']
        southern_states = ['Lagos', 'Ogun', 'Oyo', 'Osun', 'Ondo', 'Ekiti', 'Rivers', 'Cross River', 
                        'Akwa Ibom', 'Bayelsa', 'Delta', 'Edo', 'Anambra', 'Enugu', 'Imo', 'Abia', 'Ebonyi']

        # Categorize states as Northern or Southern
        def categorize_region(state):
            if state in northern_states:
                return 'Northern Nigeria'
            elif state in southern_states:
                return 'Southern Nigeria'
            else:
                return 'Other/Unknown'

        filtered_df['Region'] = filtered_df['State'].apply(categorize_region)

        # Calculate sales by region
        region_sales = filtered_df.groupby('Region')['Total Sale'].sum().reset_index()
        region_sales = region_sales[region_sales['Region'].isin(['Northern Nigeria', 'Southern Nigeria'])]

        # Answer the research question
        if len(region_sales) >= 2:
            top_region = region_sales.loc[region_sales['Total Sale'].idxmax(), 'Region']
            top_region_revenue = region_sales['Total Sale'].max()
            st.success(f"**Answer: {top_region}** generates higher sales with ₦{top_region_revenue:,.0f}")
        else:
            st.warning("Insufficient data to compare Northern and Southern Nigeria")

        # Visualization: Pie chart comparison
        if len(region_sales) >= 2:
            chart_5 = alt.Chart(region_sales).mark_arc().encode(
                theta=alt.Theta('Total Sale:Q'),
                color=alt.Color('Region:N', scale=alt.Scale(range=['#ff7f0e', '#1f77b4'])),
                tooltip=[
                    alt.Tooltip('Region:N', title='Region'),
                    alt.Tooltip('Total Sale:Q', format=',.0f', title='Sales (₦)')
                ]
            ).properties(
                width=400,
                height=400,
                title='Sales Comparison: Northern vs Southern Nigeria'
        )

        st.altair_chart(chart_5, use_container_width=True)

        # Display comparison data
        st.subheader("Regional Sales Comparison")
        region_display = region_sales.copy()
        region_display['Sales (₦)'] = region_display['Total Sale'].apply(lambda x: f"₦{x:,.0f}")
        region_display['Percentage'] = (region_display['Total Sale'] / region_display['Total Sale'].sum() * 100).round(1)
        st.dataframe(region_display[['Region', 'Sales (₦)', 'Percentage']])

        # Research Question: What is the sales frequency pattern by channel?
        #st.header("🔍 Research Question Analysis")
        st.subheader("6. What is the Sales Frequency Pattern by Channel?")

        # Calculate sales frequency (number of transactions) by channel
        channel_frequency = filtered_df.groupby('Sales Channel').agg({
            'Order ID': 'count',  # Number of transactions
            'Total Sale': 'sum'   # Total revenue
        }).reset_index()
        channel_frequency.rename(columns={'Order ID': 'Transaction_Count'}, inplace=True)

        # Calculate average sale per transaction
        channel_frequency['Avg_Sale_Per_Transaction'] = channel_frequency['Total Sale'] / channel_frequency['Transaction_Count']
        channel_frequency = channel_frequency.sort_values('Transaction_Count', ascending=False)

        # Answer the research question
        most_frequent_channel = channel_frequency.iloc[0]['Sales Channel']
        most_frequent_count = channel_frequency.iloc[0]['Transaction_Count']
        st.success(f"**Answer: {most_frequent_channel}** has the highest frequency with {most_frequent_count:,} transactions")

        # Visualization: Bar chart for transaction frequency
        chart_6 = alt.Chart(channel_frequency).mark_bar(
            color='purple',
            cornerRadiusTopLeft=5,
            cornerRadiusTopRight=5
        ).encode(
            x=alt.X('Transaction_Count:Q', title='Number of Transactions'),
            y=alt.Y('Sales Channel:N', sort='-x', title='Sales Channel'),
            tooltip=[
                alt.Tooltip('Sales Channel:N', title='Sales Channel'),
                alt.Tooltip('Transaction_Count:Q', format=',d', title='Transactions'),
                alt.Tooltip('Avg_Sale_Per_Transaction:Q', format=',.0f', title='Avg Sale (₦)')
            ]
        ).properties(
            width=600,
            height=400,
            title='Sales Frequency Pattern by Channel'
        )

        st.altair_chart(chart_6, use_container_width=True)

        # Display frequency analysis
        st.subheader("Channel Frequency Analysis")
        frequency_display = channel_frequency.copy()
        frequency_display['Average Sale (₦)'] = frequency_display['Avg_Sale_Per_Transaction'].apply(lambda x: f"₦{x:,.0f}")
        frequency_display['Total Revenue (₦)'] = frequency_display['Total Sale'].apply(lambda x: f"₦{x:,.0f}")
        st.dataframe(frequency_display[['Sales Channel', 'Transaction_Count', 'Average Sale (₦)', 'Total Revenue (₦)']].rename(columns={'Transaction_Count': 'Number of Transactions'}))
    

            

except FileNotFoundError:
    st.error("The file was not found. Please check the file path.")
except pd.errors.EmptyDataError:
    st.error("The file is empty. Please check the file contents.")
except Exception as e:
    st.error(f"An error occurred: {e}")