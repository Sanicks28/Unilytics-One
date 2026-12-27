import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta
import random

from database import get_connection, initialise_database

initialise_database()

st.set_page_config(
    page_title="Unilytics One",
    page_icon="📊",
    layout="wide"
)

st.title("Unilytics One")
st.caption("Together as One. Built for All.")

st.markdown(
    "Bringing business activities, customer experience "
    "and performance insights into one integrated platform."
)

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Go to",
    [
        "Business Performance",
        "Operations Management",
        "Business Insights",
        "Improvements & Reports"
    ]
)

# ---------------------------------
# SAMPLE SALES DATA
# ---------------------------------

targets = {
    "Monday": 3000,
    "Tuesday": 11000,
    "Wednesday": 18000,
    "Thursday": 25000,
    "Friday": 8000,
    "Saturday": 3500
}

random.seed(42)

end_date = date(2026, 11, 28)
start_date = end_date - timedelta(days=27)

sales_records = []
current_date = start_date

while current_date <= end_date:
    day_name = current_date.strftime("%A")

    if day_name in targets:
        target = targets[day_name]
        variation = random.uniform(0.75, 1.25)
        actual_sales = round(target * variation, 2)

        sales_records.append({
            "Date": current_date,
            "Day": day_name,
            "Target": target,
            "Sales": actual_sales
        })

    current_date += timedelta(days=1)

sales_df = pd.DataFrame(sales_records)

sales_df["Variance"] = sales_df["Sales"] - sales_df["Target"]
sales_df["Achievement %"] = (
    sales_df["Sales"] / sales_df["Target"] * 100
)

# ---------------------------------
# BUSINESS PERFORMANCE
# ---------------------------------

if page == "Business Performance":

    st.header("Business Performance")
    st.caption("Illustrative sample data | 4 weeks")

    date_range = st.date_input(
        "Select reporting period",
        value=(start_date, end_date)
    )

    if len(date_range) == 2:

        filtered_df = sales_df[
            (sales_df["Date"] >= date_range[0]) &
            (sales_df["Date"] <= date_range[1])
        ]

    else:
        filtered_df = sales_df

    if not filtered_df.empty:

        total_sales = filtered_df["Sales"].sum()
        total_target = filtered_df["Target"].sum()
        variance = total_sales - total_target
        achievement = total_sales / total_target * 100

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Sales", f"£{total_sales:,.0f}")
        col2.metric("Total Target", f"£{total_target:,.0f}")
        col3.metric("Variance", f"£{variance:,.0f}")
        col4.metric("Target Achievement", f"{achievement:.1f}%")

        st.divider()

        daily_chart = px.bar(
            filtered_df,
            x="Date",
            y=["Sales", "Target"],
            barmode="group",
            title="Daily Sales vs Target",
            labels={
                "value": "Amount (£)",
                "Date": "Trading Date"
            }
        )

        st.plotly_chart(daily_chart, use_container_width=True)

        st.divider()

        weekday_summary = (
            filtered_df.groupby("Day", as_index=False)
            .agg(
                Sales=("Sales", "sum"),
                Target=("Target", "sum")
            )
        )

        weekday_order = [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday"
        ]

        weekday_summary["Day"] = pd.Categorical(
            weekday_summary["Day"],
            categories=weekday_order,
            ordered=True
        )

        weekday_summary = weekday_summary.sort_values("Day")

        weekday_chart = px.bar(
            weekday_summary,
            x="Day",
            y="Sales",
            title="Sales by Trading Day",
            labels={
                "Sales": "Sales (£)",
                "Day": "Trading Day"
            }
        )

        st.plotly_chart(weekday_chart, use_container_width=True)

        st.divider()

        st.subheader("Sales Performance Data")

        display_df = filtered_df.copy()
        display_df["Date"] = display_df["Date"].astype(str)

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("No sales records available for this period.")

# ---------------------------------
# OPERATIONS MANAGEMENT
# ---------------------------------

elif page == "Operations Management":

    st.header("Operations Management")

    conn = get_connection()

    # ---------------------------------
    # PERFORMANCE TARGET INITIALISATION
    # ---------------------------------

    default_targets = {
        "Monday": 3000,
        "Tuesday": 11000,
        "Wednesday": 18000,
        "Thursday": 25000,
        "Friday": 8000,
        "Saturday": 3500
    }

    existing_targets = pd.read_sql_query(
        "SELECT * FROM targets", conn
    )

    if existing_targets.empty:

        for day, target in default_targets.items():

            conn.execute(
                "INSERT INTO targets (day, target) VALUES (?, ?)",
                (day, target)
            )

        conn.commit()

    # ---------------------------------
    # MENU-BASED STOCK INITIALISATION
    # ---------------------------------

    stock_items = [

        # Gin
        ("Sipsmith", "Gin", 12, "bottles", 4, "Normal"),
        ("Sipsmith Lemon Drizzle", "Gin", 6, "bottles", 2, "Normal"),
        ("Sipsmith Zesty Orange", "Gin", 6, "bottles", 2, "Normal"),
        ("Sipsmith FreeGlider 0%", "Gin", 4, "bottles", 2, "Normal"),
        ("Anno Sloe Gin", "Gin", 5, "bottles", 2, "Normal"),
        ("Bombay Sapphire", "Gin", 12, "bottles", 4, "Normal"),
        ("Dockyard Gin", "Gin", 8, "bottles", 3, "Normal"),
        ("Gordons Pink", "Gin", 8, "bottles", 3, "Normal"),
        ("Hendrick's", "Gin", 6, "bottles", 2, "Normal"),
        ("Monkey 47", "Gin", 4, "bottles", 2, "Normal"),
        ("Tanqueray N°10", "Gin", 6, "bottles", 2, "Normal"),
        ("Warners Rhubarb", "Gin", 5, "bottles", 2, "Normal"),

        # Vodka
        ("Spismith Sipping Vodka", "Vodka", 8, "bottles", 3, "Normal"),
        ("Absolut", "Vodka", 12, "bottles", 4, "Normal"),
        ("Absolut Vanilia", "Vodka", 6, "bottles", 2, "Normal"),
        ("Eve Apple", "Vodka", 5, "bottles", 2, "Normal"),
        ("Dockyard Vodka Triple Grain", "Vodka", 6, "bottles", 2, "Normal"),

        # Rum
        ("Sailor Jerry", "Rum", 6, "bottles", 2, "Normal"),
        ("Bacardi", "Rum", 8, "bottles", 3, "Normal"),
        ("Bacardi Spiced", "Rum", 6, "bottles", 2, "Normal"),
        ("Captain Morgan Dark", "Rum", 5, "bottles", 2, "Normal"),
        ("Kraken Black Spiced", "Rum", 5, "bottles", 2, "Normal"),
        ("Malibu", "Rum", 6, "bottles", 2, "Normal"),

        # Whisky
        ("Cotswold", "Whisky", 4, "bottles", 2, "Normal"),
        ("Dalwhinnie 15YO", "Whisky", 3, "bottles", 1, "Normal"),
        ("Glenfiddich 12YO", "Whisky", 5, "bottles", 2, "Normal"),
        ("Glenlivet", "Whisky", 4, "bottles", 2, "Normal"),
        ("Hibiki", "Whisky", 2, "bottles", 1, "Normal"),
        ("Lagavulin 16YO", "Whisky", 2, "bottles", 1, "Normal"),
        ("Laphroaig 10YO", "Whisky", 3, "bottles", 1, "Normal"),
        ("Macallan 12YO", "Whisky", 3, "bottles", 1, "Normal"),
        ("Talisker 10YO", "Whisky", 3, "bottles", 1, "Normal"),
        ("Woodford Reserve", "Whisky", 5, "bottles", 2, "Normal"),
        ("Famous Grouse", "Whisky", 8, "bottles", 3, "Normal"),
        ("Monkey Shoulder", "Whisky", 5, "bottles", 2, "Normal"),
        ("Bushmills Blackbush 10YO", "Whisky", 4, "bottles", 2, "Normal"),
        ("Jamesons", "Whisky", 8, "bottles", 3, "Normal"),
        ("Gentleman Jack", "Whisky", 4, "bottles", 2, "Normal"),
        ("Jack Daniels", "Whisky", 8, "bottles", 3, "Normal"),
        ("Makers Mark", "Whisky", 4, "bottles", 2, "Normal"),
        ("Tincup America Colorado", "Whisky", 3, "bottles", 1, "Normal"),
        ("Wild Turkey 101", "Whisky", 4, "bottles", 2, "Normal"),

        # Brandy
        ("Courvoisier", "Brandy", 3, "bottles", 1, "Normal"),

        # Tequila
        ("Silver Patron", "Tequila", 4, "bottles", 2, "Normal"),
        ("Patron XO Cafe", "Tequila", 3, "bottles", 1, "Normal"),
        ("Tequila Rose", "Tequila", 5, "bottles", 2, "Normal"),

        # Liqueurs & Aperitifs
        ("Amaretto", "Liqueurs & Aperitifs", 4, "bottles", 2, "Normal"),
        ("Aperol", "Liqueurs & Aperitifs", 8, "bottles", 3, "Normal"),
        ("Baileys", "Liqueurs & Aperitifs", 6, "bottles", 2, "Normal"),
        ("Campari", "Liqueurs & Aperitifs", 4, "bottles", 2, "Normal"),
        ("Cherry Brandy", "Liqueurs & Aperitifs", 3, "bottles", 1, "Normal"),
        ("Cointreau", "Liqueurs & Aperitifs", 3, "bottles", 1, "Normal"),
        ("Jagermeister", "Liqueurs & Aperitifs", 5, "bottles", 2, "Normal"),
        ("Kahlua", "Liqueurs & Aperitifs", 4, "bottles", 2, "Normal"),
        ("Limoncello", "Liqueurs & Aperitifs", 4, "bottles", 2, "Normal"),
        ("Martini Extra Dry", "Liqueurs & Aperitifs", 3, "bottles", 1, "Normal"),
        ("Martini Rosso Sweet", "Liqueurs & Aperitifs", 3, "bottles", 1, "Normal"),
        ("Sambuca", "Liqueurs & Aperitifs", 4, "bottles", 2, "Normal"),

        # Draught Beer & Cask Ales
        ("Spitfire Amber", "Draught Beer & Cask Ales", 3, "kegs", 1, "Normal"),
        ("Whitstable Bay Pale Ale", "Draught Beer & Cask Ales", 3, "kegs", 1, "Normal"),
        ("Master Brew", "Draught Beer & Cask Ales", 3, "kegs", 1, "Normal"),
        ("Creekside", "Draught Beer & Cask Ales", 2, "kegs", 1, "Normal"),
        ("First Drop Session IPA", "Draught Beer & Cask Ales", 2, "kegs", 1, "Normal"),
        ("Bear Island East Coast Pale Ale", "Draught Beer & Cask Ales", 2, "kegs", 1, "Normal"),
        ("Guinness", "Draught Beer & Cask Ales", 5, "kegs", 2, "Normal"),
        ("Orchard View Cider", "Draught Beer & Cask Ales", 2, "kegs", 1, "Normal"),
        ("Birra Moretti", "Draught Beer & Cask Ales", 4, "kegs", 2, "Normal"),
        ("Singha Lager", "Draught Beer & Cask Ales", 3, "kegs", 1, "Normal"),
        ("Spitfire Lager", "Draught Beer & Cask Ales", 3, "kegs", 1, "Normal"),
        ("Whitstable Bay Lager", "Draught Beer & Cask Ales", 3, "kegs", 1, "Normal"),

        # Bottled Beer
        ("Sol", "Bottled Beer", 12, "bottles", 4, "Normal"),
        ("Peroni Gluten Free", "Bottled Beer", 12, "bottles", 4, "Normal"),

        # Cider
        ("Old Mout Berries & Cherries", "Cider", 8, "bottles", 3, "Normal"),
        ("Old Mout Kiwi & Lime", "Cider", 8, "bottles", 3, "Normal"),

        # Low & No Alcohol
        ("Guinness 0.0", "Low & No Alcohol", 8, "bottles", 3, "Normal"),
        ("Heineken 0.0", "Low & No Alcohol", 8, "bottles", 3, "Normal"),
        ("Lucky Saint Unfiltered Pilsner", "Low & No Alcohol", 6, "bottles", 2, "Normal"),
        ("Natureo White Wine Muscat 0.0", "Low & No Alcohol", 4, "bottles", 2, "Normal"),

        # Rosé Wine
        ("Rose by Matumi", "Rosé Wine", 6, "bottles", 2, "Normal"),
        ("Caliterra Sauvignon Blanc Rose", "Rosé Wine", 4, "bottles", 2, "Normal"),
        ("Saint Mitre Cuvee M Provence Rose", "Rosé Wine", 4, "bottles", 2, "Normal"),

        # White Wine
        ("Mezzora Pinot Grigio Garganega", "White Wine", 6, "bottles", 2, "Normal"),
        ("Matumi Chenin Chardonnay Viognier", "White Wine", 4, "bottles", 2, "Normal"),
        ("Vila Nova Vinho Verde", "White Wine", 4, "bottles", 2, "Normal"),
        ("Picpoul Baron de Badassiere", "White Wine", 4, "bottles", 2, "Normal"),
        ("Runnymede Island Sauvignon Marlborough", "White Wine", 6, "bottles", 2, "Normal"),
        ("2 Amigos Albarino", "White Wine", 3, "bottles", 1, "Normal"),
        ("Boonaburra Chardonnay", "White Wine", 5, "bottles", 2, "Normal"),
        ("Viognier de Pennautier", "White Wine", 3, "bottles", 1, "Normal"),
        ("Verdejo Rippa Dorii", "White Wine", 3, "bottles", 1, "Normal"),
        ("Gavi di Gavi Vigneti Lugarara", "White Wine", 3, "bottles", 1, "Normal"),
        ("Chablis Alain Geoffroy", "White Wine", 3, "bottles", 1, "Normal"),
        ("English Garden White Bacchus", "White Wine", 4, "bottles", 2, "Normal"),

        # Red Wine
        ("Anuela Merlot Colchagua Valley", "Red Wine", 6, "bottles", 2, "Normal"),
        ("Chateau Lamothe Bordeaux", "Red Wine", 4, "bottles", 2, "Normal"),
        ("Runnymede Island Pinot Noir", "Red Wine", 3, "bottles", 1, "Normal"),
        ("Mezzora Montepulciano d'Abruzzo", "Red Wine", 4, "bottles", 2, "Normal"),
        ("Boonaburra Shiraz", "Red Wine", 4, "bottles", 2, "Normal"),
        ("Septima Malbec Mendoza", "Red Wine", 4, "bottles", 2, "Normal"),
        ("Cortese Frappato Sicily", "Red Wine", 3, "bottles", 1, "Normal"),
        ("Kaiken Terroir Series", "Red Wine", 3, "bottles", 1, "Normal"),
        ("Chateau Robin La Fleur", "Red Wine", 3, "bottles", 1, "Normal"),
        ("Lionheart Barossa Shiraz", "Red Wine", 3, "bottles", 1, "Normal"),
        ("Rioja El Coto Crianza", "Red Wine", 3, "bottles", 1, "Normal"),

        # Champagne & Sparkling
        ("Castillo Perelada Brut Reserva", "Champagne & Sparkling", 4, "bottles", 2, "Normal"),
        ("Baron Fuente Brut Grande Reserve", "Champagne & Sparkling", 2, "bottles", 1, "Normal"),
        ("Charles Heidsieck Brut Reserve", "Champagne & Sparkling", 2, "bottles", 1, "Normal"),
        ("Taittinger Brut Reserve", "Champagne & Sparkling", 2, "bottles", 1, "Normal"),
        ("Gusbourne Estate Brut Reserve", "Champagne & Sparkling", 3, "bottles", 1, "Normal"),
        ("Simpsons Chalklands Classic Cuvee", "Champagne & Sparkling", 3, "bottles", 1, "Normal"),
        ("Prosecco Extra Dry FONTE", "Champagne & Sparkling", 6, "bottles", 2, "Normal"),

        # Soft Drinks & Mixers
        ("Coke", "Soft Drinks & Mixers", 24, "bottles", 8, "Normal"),
        ("Diet Coke", "Soft Drinks & Mixers", 24, "bottles", 8, "Normal"),
        ("Lemonade", "Soft Drinks & Mixers", 24, "bottles", 8, "Normal"),
        ("Coke Zero", "Soft Drinks & Mixers", 12, "bottles", 4, "Normal"),
        ("Schweppes Orange Juice", "Soft Drinks & Mixers", 6, "bottles", 2, "Normal"),
        ("Schweppes Pineapple Juice", "Soft Drinks & Mixers", 6, "bottles", 2, "Normal"),
        ("Schweppes Tomato Juice", "Soft Drinks & Mixers", 6, "bottles", 2, "Normal"),
        ("Fever-Tree Elderflower Tonic", "Soft Drinks & Mixers", 12, "bottles", 4, "Normal"),
        ("Fever-Tree Indian Tonic", "Soft Drinks & Mixers", 12, "bottles", 4, "Normal"),
        ("Fever-Tree Light Tonic", "Soft Drinks & Mixers", 12, "bottles", 4, "Normal"),
        ("Fever-Tree Ginger Ale", "Soft Drinks & Mixers", 12, "bottles", 4, "Normal"),
        ("Fever-Tree Ginger Beer", "Soft Drinks & Mixers", 12, "bottles", 4, "Normal"),
        ("Hartridge Cranberry Juice", "Soft Drinks & Mixers", 6, "bottles", 2, "Normal"),
        ("Hartridge Apple & Mango Juice", "Soft Drinks & Mixers", 6, "bottles", 2, "Normal"),
        ("Biddenden Apple Juice", "Soft Drinks & Mixers", 6, "bottles", 2, "Normal"),
        ("Kingsdown Still Water", "Soft Drinks & Mixers", 12, "bottles", 4, "Normal"),
        ("Kingsdown Sparkling Water", "Soft Drinks & Mixers", 12, "bottles", 4, "Normal"),
        ("Monster 500ml", "Soft Drinks & Mixers", 12, "cans", 4, "Normal")
    ]

    # A migration marker prevents the stock list from resetting
    # on every app refresh.

    conn.execute("""
        CREATE TABLE IF NOT EXISTS app_migrations (
            migration_name TEXT PRIMARY KEY
        )
    """)

    migration_name = "menu_stock_replacement_v1"

    migration_done = conn.execute(
        "SELECT migration_name FROM app_migrations WHERE migration_name = ?",
        (migration_name,)
    ).fetchone()

    if migration_done is None:

        conn.execute("DELETE FROM stock")

        conn.executemany(
            """
            INSERT INTO stock
            (item_name, category, quantity, unit, minimum_quantity, reorder_status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            stock_items
        )

        conn.execute(
            "INSERT INTO app_migrations (migration_name) VALUES (?)",
            (migration_name,)
        )

        conn.commit()

    # ---------------------------------
    # OPERATIONS TABS
    # ---------------------------------

    tab1, tab2, tab3 = st.tabs(
        ["Performance Targets", "Event Management", "Stock & Supply"]
    )

    # ---------------------------------
    # PERFORMANCE TARGETS
    # ---------------------------------

    with tab1:

        st.subheader("Daily Performance Targets")

        targets_df = pd.read_sql_query(
            "SELECT day, target FROM targets", conn
        )

        edited_targets = st.data_editor(
            targets_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "day": st.column_config.TextColumn(
                    "Trading Day", disabled=True
                ),
                "target": st.column_config.NumberColumn(
                    "Target (£)", min_value=0, step=500
                )
            },
            key="target_editor"
        )

        if st.button("Save Targets", key="save_targets"):

            for _, row in edited_targets.iterrows():

                conn.execute(
                    "UPDATE targets SET target = ? WHERE day = ?",
                    (row["target"], row["day"])
                )

            conn.commit()
            st.success("Targets saved successfully!")
            st.rerun()

        st.caption(
            "Targets can be adjusted to reflect events, "
            "seasonality or expected trading conditions."
        )

    # ---------------------------------
    # EVENT MANAGEMENT
    # ---------------------------------

    with tab2:

        st.subheader("Event Bookings")

        with st.form("add_event_form"):

            event_name = st.text_input("Event / Booking Name")

            event_date = st.date_input(
                "Event Date", value=date.today()
            )

            booking_status = st.selectbox(
                "Booking Status",
                ["Pending", "Confirmed", "Cancelled"]
            )

            deposit_status = st.selectbox(
                "Deposit Status",
                ["Pending", "Paid"]
            )

            deposit_amount = st.number_input(
                "Deposit Amount (£)",
                min_value=0.0,
                step=50.0
            )

            notes = st.text_area("Preparation Notes")

            submit_event = st.form_submit_button("Add Booking")

            if submit_event:

                if event_name.strip():

                    conn.execute(
                        """
                        INSERT INTO events
                        (event_name, event_date, booking_status,
                        deposit_status, deposit_amount, notes)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            event_name.strip(),
                            event_date.isoformat(),
                            booking_status,
                            deposit_status,
                            deposit_amount,
                            notes
                        )
                    )

                    conn.commit()
                    st.success("Booking added successfully!")
                    st.rerun()

                else:
                    st.warning("Please enter a booking name.")

        st.divider()

        events_df = pd.read_sql_query(
            "SELECT * FROM events ORDER BY event_date", conn
        )

        if not events_df.empty:

            st.subheader("Existing Bookings")

            st.dataframe(
                events_df,
                use_container_width=True,
                hide_index=True
            )

            event_id = st.selectbox(
                "Select booking to update",
                events_df["id"].tolist(),
                key="event_update_id"
            )

            selected_event = events_df[
                events_df["id"] == event_id
            ].iloc[0]

            with st.form("update_event_form"):

                updated_status = st.selectbox(
                    "Update Booking Status",
                    ["Pending", "Confirmed", "Cancelled"],
                    index=["Pending", "Confirmed", "Cancelled"].index(
                        selected_event["booking_status"]
                    )
                )

                updated_deposit = st.selectbox(
                    "Update Deposit Status",
                    ["Pending", "Paid"],
                    index=["Pending", "Paid"].index(
                        selected_event["deposit_status"]
                    )
                )

                update_event = st.form_submit_button("Update Booking")

                if update_event:

                    conn.execute(
                        """
                        UPDATE events
                        SET booking_status = ?, deposit_status = ?
                        WHERE id = ?
                        """,
                        (updated_status, updated_deposit, event_id)
                    )

                    conn.commit()
                    st.success("Booking updated!")
                    st.rerun()

        else:
            st.info("No bookings have been added yet.")

    # ---------------------------------
    # STOCK & SUPPLY
    # ---------------------------------

    with tab3:

        st.subheader("Stock & Supply Management")

        st.caption(
            "Illustrative stock quantities and reorder thresholds "
            "for the prototype."
        )

        stock_df = pd.read_sql_query(
            "SELECT * FROM stock ORDER BY category, item_name", conn
        )

        if not stock_df.empty:

            low_stock = stock_df[
                stock_df["quantity"] <= stock_df["minimum_quantity"]
            ]

            col1, col2 = st.columns(2)

            col1.metric("Total Stock Items", len(stock_df))
            col2.metric("Items Requiring Reorder", len(low_stock))

            if not low_stock.empty:

                st.warning("Items at or below minimum stock level")

                st.dataframe(
                    low_stock[
                        [
                            "item_name",
                            "category",
                            "quantity",
                            "unit",
                            "minimum_quantity"
                        ]
                    ],
                    use_container_width=True,
                    hide_index=True
                )

            st.divider()

            # Category filter

            st.subheader("Inventory by Category")

            categories = ["All Categories"] + sorted(
                stock_df["category"].unique().tolist()
            )

            selected_category = st.selectbox(
                "Filter stock category",
                categories,
                key="stock_category_filter"
            )

            if selected_category == "All Categories":
                filtered_stock = stock_df.copy()
            else:
                filtered_stock = stock_df[
                    stock_df["category"] == selected_category
                ].copy()

            st.subheader("Update Inventory")

            edited_stock = st.data_editor(
                filtered_stock,
                use_container_width=True,
                hide_index=True,
                disabled=["id", "item_name", "category", "unit", "reorder_status"],
                column_config={
                    "quantity": st.column_config.NumberColumn(
                        "Quantity", min_value=0, step=1
                    ),
                    "minimum_quantity": st.column_config.NumberColumn(
                        "Minimum Stock", min_value=0, step=1
                    )
                },
                key="stock_editor"
            )

            if st.button("Save Stock Changes", key="save_stock"):

                for _, row in edited_stock.iterrows():

                    status = (
                        "Reorder"
                        if row["quantity"] <= row["minimum_quantity"]
                        else "Normal"
                    )

                    conn.execute(
                        """
                        UPDATE stock
                        SET quantity = ?, minimum_quantity = ?, reorder_status = ?
                        WHERE id = ?
                        """,
                        (
                            row["quantity"],
                            row["minimum_quantity"],
                            status,
                            row["id"]
                        )
                    )

                conn.commit()
                st.success("Stock updated successfully!")
                st.rerun()

        else:
            st.warning("No stock records found.")

        st.divider()

        st.subheader("Add Stock Item")

        with st.form("add_stock_form"):

            new_item = st.text_input("Item Name")

            new_category = st.selectbox(
                "Category",
                [
                    "Gin",
                    "Vodka",
                    "Rum",
                    "Whisky",
                    "Brandy",
                    "Tequila",
                    "Liqueurs & Aperitifs",
                    "Draught Beer & Cask Ales",
                    "Bottled Beer",
                    "Cider",
                    "Low & No Alcohol",
                    "Rosé Wine",
                    "White Wine",
                    "Red Wine",
                    "Champagne & Sparkling",
                    "Soft Drinks & Mixers",
                    "Other"
                ]
            )

            new_quantity = st.number_input(
                "Current Quantity", min_value=0.0, step=1.0
            )

            new_unit = st.selectbox(
                "Unit",
                ["kegs", "bottles", "cans", "cases", "boxes", "units", "other"]
            )

            new_minimum = st.number_input(
                "Minimum Stock Level", min_value=0.0, step=1.0
            )

            add_stock = st.form_submit_button("Add Stock Item")

            if add_stock:

                if new_item.strip():

                    status = (
                        "Reorder"
                        if new_quantity <= new_minimum
                        else "Normal"
                    )

                    conn.execute(
                        """
                        INSERT INTO stock
                        (item_name, category, quantity, unit,
                        minimum_quantity, reorder_status)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            new_item.strip(),
                            new_category,
                            new_quantity,
                            new_unit,
                            new_minimum,
                            status
                        )
                    )

                    conn.commit()
                    st.success("Stock item added!")
                    st.rerun()

                else:
                    st.warning("Please enter an item name.")

    conn.close()

# ---------------------------------
# BUSINESS INSIGHTS
# ---------------------------------

elif page == "Business Insights":

    st.header("Business Insights")
    st.caption("Illustrative prototype observations generated from sample sales and operational records.")

    # SALES PERFORMANCE
    st.subheader("Sales Performance Analysis")

    total_sales = sales_df["Sales"].sum()
    total_target = sales_df["Target"].sum()
    achievement = (total_sales / total_target * 100) if total_target else 0
    variance = total_sales - total_target

    col1, col2, col3 = st.columns(3)
    col1.metric("Sales Recorded", f"£{total_sales:,.0f}")
    col2.metric("Target Achievement", f"{achievement:.1f}%")
    col3.metric("Sales Variance", f"£{variance:,.0f}")

    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    weekday_insights = (
        sales_df.groupby("Day", as_index=False)
        .agg(Sales=("Sales", "sum"), Target=("Target", "sum"))
    )
    weekday_insights["Day"] = pd.Categorical(
        weekday_insights["Day"], categories=weekday_order, ordered=True
    )
    weekday_insights = weekday_insights.sort_values("Day")
    weekday_insights["Achievement %"] = (
        weekday_insights["Sales"] / weekday_insights["Target"] * 100
    )

    best_day = weekday_insights.loc[weekday_insights["Sales"].idxmax()]
    below_target_days = weekday_insights[weekday_insights["Sales"] < weekday_insights["Target"]]
    above_target_days = weekday_insights[weekday_insights["Sales"] >= weekday_insights["Target"]]

    col1, col2 = st.columns(2)
    col1.metric("Highest Sales Day", str(best_day["Day"]), f"£{best_day['Sales']:,.0f}")
    col2.metric("Days Meeting / Exceeding Target", len(above_target_days), f"Out of {len(weekday_insights)} trading days")

    achievement_chart = px.bar(
        weekday_insights, x="Day", y="Achievement %",
        title="Target Achievement by Trading Day",
        labels={"Day": "Trading Day", "Achievement %": "Target Achievement (%)"}
    )
    achievement_chart.add_hline(y=100, line_dash="dash", annotation_text="100% Target")
    st.plotly_chart(achievement_chart, use_container_width=True)
    st.dataframe(weekday_insights, use_container_width=True, hide_index=True)

    st.subheader("Sales Observations")
    st.info(
        f"{best_day['Day']} recorded the highest total sales among the trading days "
        f"in the illustrative dataset, with £{best_day['Sales']:,.0f}."
    )
    if not below_target_days.empty:
        st.warning(
            f"{len(below_target_days)} trading day(s) recorded sales below their "
            "combined targets in the illustrative dataset."
        )
        st.dataframe(
            below_target_days[["Day", "Sales", "Target", "Achievement %"]],
            use_container_width=True, hide_index=True
        )
    else:
        st.success("All trading days met or exceeded their targets in the illustrative dataset.")

    st.divider()

    # INVENTORY INSIGHTS
    st.subheader("Inventory Insights")
    conn = get_connection()
    stock_df = pd.read_sql_query("SELECT * FROM stock", conn)
    events_df = pd.read_sql_query("SELECT * FROM events", conn)
    conn.close()

    if not stock_df.empty:
        low_stock_df = stock_df[stock_df["quantity"] <= stock_df["minimum_quantity"]]
        col1, col2, col3 = st.columns(3)
        col1.metric("Products Tracked", len(stock_df))
        col2.metric("Low Stock Products", len(low_stock_df))
        col3.metric("Categories Tracked", stock_df["category"].nunique())

        if not low_stock_df.empty:
            st.warning(f"{len(low_stock_df)} product(s) are at or below their minimum stock threshold.")
            st.dataframe(
                low_stock_df[["item_name", "category", "quantity", "unit", "minimum_quantity"]],
                use_container_width=True, hide_index=True
            )
        else:
            st.success("No products are currently at or below their minimum stock threshold.")

        category_summary = (
            stock_df.groupby("category").size().reset_index(name="Product Count")
        )
        st.subheader("Inventory Distribution by Category")
        inventory_chart = px.bar(
            category_summary, x="category", y="Product Count",
            title="Products Tracked by Category",
            labels={"category": "Category", "Product Count": "Number of Products"}
        )
        inventory_chart.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(inventory_chart, use_container_width=True)
    else:
        st.info("No inventory records are available.")

    st.divider()

    # EVENT MANAGEMENT INSIGHTS
    st.subheader("Event Management Insights")
    if not events_df.empty:
        total_events = len(events_df)
        confirmed_events = (events_df["booking_status"] == "Confirmed").sum()
        pending_events = (events_df["booking_status"] == "Pending").sum()
        cancelled_events = (events_df["booking_status"] == "Cancelled").sum()
        deposits_pending = (events_df["deposit_status"] == "Pending").sum()
        deposits_paid = (events_df["deposit_status"] == "Paid").sum()

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Booking Records", total_events)
        col2.metric("Confirmed", confirmed_events)
        col3.metric("Pending Bookings", pending_events)
        col4.metric("Cancelled", cancelled_events)

        st.subheader("Booking Status Distribution")
        booking_chart = px.pie(events_df, names="booking_status", title="Event Booking Status")
        st.plotly_chart(booking_chart, use_container_width=True)

        st.subheader("Deposit Status")
        col1, col2 = st.columns(2)
        col1.metric("Deposits Paid", deposits_paid)
        col2.metric("Deposits Pending", deposits_pending)

        deposit_counts = (
            events_df["deposit_status"].value_counts()
            .rename_axis("Deposit Status")
            .reset_index(name="Bookings")
        )
        deposit_chart = px.bar(
            deposit_counts, x="Deposit Status", y="Bookings",
            title="Deposit Status Distribution"
        )
        st.plotly_chart(deposit_chart, use_container_width=True)

        if deposits_pending > 0:
            st.warning(f"{deposits_pending} booking(s) have a pending deposit status in the current records.")
        else:
            st.success("All recorded bookings currently show a paid deposit status.")
    else:
        st.info("No event booking records are available for generating event observations.")

    st.divider()
    st.subheader("Business Summary")
    st.markdown(
        """
        This section brings together sales performance, stock monitoring and event booking information to support business review and decision-making.

        - **Sales:** Review trading-day performance against targets.
        - **Inventory:** Identify products requiring replenishment.
        - **Events:** Monitor booking and deposit statuses.
        - **Performance review:** Use observed patterns to identify areas that may require further investigation.

        *All figures and observations in this Phase 1 prototype are illustrative and are not verified business records.*
        """
    )

# ---------------------------------
# IMPROVEMENTS & REPORTS
# ---------------------------------

elif page == "Improvements & Reports":

    st.header("Improvements & Reports")
    st.caption("Review customer reputation, track improvement actions and prepare management reports.")

    conn = get_connection()

    # Create the improvement table if it does not already exist.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS improvement_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action_title TEXT NOT NULL,
            description TEXT,
            priority TEXT NOT NULL,
            status TEXT NOT NULL,
            due_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Free local storage for a small, manually collected sample of Google reviews.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS google_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reviewer_name TEXT,
            rating INTEGER NOT NULL,
            review_date TEXT,
            review_text TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()

    reviews_tab, actions_tab, reports_tab = st.tabs(
        ["Google Reviews", "Improvement Actions", "Reports"]
    )

    # ---------------------------------
    # GOOGLE REVIEWS — FREE MANUAL SAMPLE
    # ---------------------------------

    with reviews_tab:

        st.subheader("Jamaica Wine House — Google Reviews")
        st.caption(
            "A small sample of genuine reviews can be recorded here for analysis. "
            "This free prototype does not connect to Google or fetch reviews automatically."
        )

        google_maps_url = (
            "https://www.google.com/maps/search/?api=1&query="
            "Jamaica+Wine+House+London"
        )
        st.link_button("Open Jamaica Wine House on Google Maps", google_maps_url)

        st.info(
            "To use this section, open the Google listing, choose a small sample of "
            "reviews, and enter their visible rating, date and comment below. "
            "Only enter genuine review details — do not create example reviews."
        )

        with st.form("add_google_review_form", clear_on_submit=True):
            reviewer_name = st.text_input(
                "Reviewer name (optional)",
                placeholder="Name shown on the Google review"
            )
            review_rating = st.selectbox(
                "Star rating",
                [5, 4, 3, 2, 1],
                format_func=lambda value: f"{value} / 5 stars"
            )
            review_date = st.date_input(
                "Review date",
                value=date.today()
            )
            review_text = st.text_area(
                "Review comment",
                placeholder="Enter the review text as it appears on Google..."
            )
            save_review = st.form_submit_button("Add Review to Sample")

            if save_review:
                if review_text.strip():
                    conn.execute(
                        """
                        INSERT INTO google_reviews
                        (reviewer_name, rating, review_date, review_text)
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            reviewer_name.strip() or "Google reviewer",
                            int(review_rating),
                            review_date.isoformat(),
                            review_text.strip()
                        )
                    )
                    conn.commit()
                    st.success("Review added to your local sample.")
                    st.rerun()
                else:
                    st.warning("Please enter the review comment before saving.")

        st.divider()
        st.subheader("Review Sample Overview")

        google_reviews_df = pd.read_sql_query(
            """
            SELECT id, reviewer_name, rating, review_date, review_text
            FROM google_reviews
            ORDER BY review_date DESC, id DESC
            """,
            conn
        )

        if not google_reviews_df.empty:
            average_rating = google_reviews_df["rating"].mean()
            total_sample_reviews = len(google_reviews_df)
            five_star_reviews = int((google_reviews_df["rating"] == 5).sum())

            review_col1, review_col2, review_col3 = st.columns(3)
            review_col1.metric("Reviews in Sample", total_sample_reviews)
            review_col2.metric("Average Sample Rating", f"{average_rating:.1f} / 5")
            review_col3.metric("5-Star Reviews", five_star_reviews)

            rating_counts = (
                google_reviews_df["rating"]
                .value_counts()
                .reindex([5, 4, 3, 2, 1], fill_value=0)
                .rename_axis("Star Rating")
                .reset_index(name="Number of Reviews")
            )
            rating_chart = px.bar(
                rating_counts,
                x="Star Rating",
                y="Number of Reviews",
                title="Ratings in the Manually Collected Sample"
            )
            st.plotly_chart(rating_chart, use_container_width=True)

            st.subheader("Recorded Google Reviews")
            for _, review in google_reviews_df.iterrows():
                with st.container(border=True):
                    reviewer = review["reviewer_name"] or "Google reviewer"
                    st.write(f"**{reviewer}** · {int(review['rating'])}/5 stars")
                    st.caption(str(review["review_date"]))
                    st.write(review["review_text"])

            st.download_button(
                "Download Review Sample (CSV)",
                data=google_reviews_df.drop(columns=["id"]).to_csv(index=False).encode("utf-8"),
                file_name="unilytics_google_review_sample.csv",
                mime="text/csv"
            )
        else:
            st.info("No reviews have been added yet. Add a few genuine Google reviews to begin the sample analysis.")

        st.caption(
            "This is a manually collected sample, not a live Google feed or a complete "
            "record of all Google reviews. The sample average represents only the reviews entered here."
        )

    # ---------------------------------
    # IMPROVEMENT ACTIONS
    # ---------------------------------

    with actions_tab:

        st.subheader("Create an Improvement Action")
        st.caption("Turn an observed issue or opportunity into a trackable action.")

        with st.form("improvement_action_form", clear_on_submit=True):

            action_title = st.text_input(
                "Action Title",
                placeholder="e.g. Review Thursday stock preparation"
            )

            action_description = st.text_area(
                "Description",
                placeholder="Describe what needs to be improved..."
            )

            action_priority = st.selectbox(
                "Priority",
                ["Low", "Medium", "High"]
            )

            action_due_date = st.date_input(
                "Target Completion Date",
                value=date.today() + timedelta(days=7)
            )

            save_action = st.form_submit_button("Add Improvement Action")

            if save_action:

                if action_title.strip():

                    conn.execute(
                        """
                        INSERT INTO improvement_actions
                        (action_title, description, priority, status, due_date)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            action_title.strip(),
                            action_description.strip(),
                            action_priority,
                            "Not Started",
                            action_due_date.isoformat()
                        )
                    )

                    conn.commit()
                    st.success("Improvement action added.")
                    st.rerun()

                else:
                    st.warning("Please enter an action title.")

        st.divider()
        st.subheader("Track Improvement Actions")

        actions_df = pd.read_sql_query(
            """
            SELECT id, action_title, description, priority, status, due_date
            FROM improvement_actions
            ORDER BY
                CASE priority
                    WHEN 'High' THEN 1
                    WHEN 'Medium' THEN 2
                    ELSE 3
                END,
                due_date
            """,
            conn
        )

        if not actions_df.empty:

            col1, col2, col3 = st.columns(3)
            col1.metric("Total Actions", len(actions_df))
            col2.metric("Not Started", int((actions_df["status"] == "Not Started").sum()))
            col3.metric("Completed", int((actions_df["status"] == "Completed").sum()))

            st.dataframe(
                actions_df,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Update Action Status")

            action_options = {
                f"{row['id']} - {row['action_title']}": int(row["id"])
                for _, row in actions_df.iterrows()
            }

            selected_action_label = st.selectbox(
                "Select an action",
                list(action_options.keys()),
                key="selected_improvement_action"
            )

            selected_action_id = action_options[selected_action_label]
            selected_action = actions_df[
                actions_df["id"] == selected_action_id
            ].iloc[0]

            status_options = ["Not Started", "In Progress", "Completed"]

            with st.form("update_improvement_action_form"):

                updated_status = st.selectbox(
                    "New Status",
                    status_options,
                    index=status_options.index(selected_action["status"])
                    if selected_action["status"] in status_options else 0
                )

                update_action = st.form_submit_button("Update Status")

                if update_action:

                    conn.execute(
                        """
                        UPDATE improvement_actions
                        SET status = ?
                        WHERE id = ?
                        """,
                        (updated_status, selected_action_id)
                    )

                    conn.commit()
                    st.success("Improvement action updated.")
                    st.rerun()

        else:
            st.info("No improvement actions have been created yet.")

    # ---------------------------------
    # MANAGEMENT REPORTS
    # ---------------------------------

    with reports_tab:

        st.subheader("Management Report")
        st.caption("A period-based summary for management review — separate from the daily performance dashboard.")

        report_period = st.date_input(
            "Report period",
            value=(start_date, end_date),
            key="management_report_period"
        )

        if len(report_period) == 2:
            report_start, report_end = report_period
        else:
            report_start, report_end = start_date, end_date

        period_sales = sales_df[
            (sales_df["Date"] >= report_start) &
            (sales_df["Date"] <= report_end)
        ].copy()

        report_actions = pd.read_sql_query(
            "SELECT * FROM improvement_actions ORDER BY due_date", conn
        )
        report_stock = pd.read_sql_query("SELECT * FROM stock", conn)
        report_events = pd.read_sql_query("SELECT * FROM events", conn)
        report_reviews = pd.read_sql_query(
            "SELECT * FROM google_reviews ORDER BY review_date DESC", conn
        )

        if not report_reviews.empty:
            report_reviews = report_reviews[
                (report_reviews["review_date"] >= report_start.isoformat()) &
                (report_reviews["review_date"] <= report_end.isoformat())
            ].copy()

        if not report_events.empty and "event_date" in report_events.columns:
            report_events = report_events[
                (report_events["event_date"] >= report_start.isoformat()) &
                (report_events["event_date"] <= report_end.isoformat())
            ].copy()

        period_sales_total = period_sales["Sales"].sum() if not period_sales.empty else 0
        period_target_total = period_sales["Target"].sum() if not period_sales.empty else 0
        period_variance = period_sales_total - period_target_total
        period_achievement = (period_sales_total / period_target_total * 100) if period_target_total else 0
        low_stock_count = (
            int((report_stock["quantity"] <= report_stock["minimum_quantity"]).sum())
            if not report_stock.empty else 0
        )
        completed_actions = int((report_actions["status"] == "Completed").sum()) if not report_actions.empty else 0
        open_actions = int((report_actions["status"] != "Completed").sum()) if not report_actions.empty else 0
        review_sample_count = len(report_reviews)
        review_sample_average = (
            float(report_reviews["rating"].mean())
            if not report_reviews.empty else None
        )

        st.markdown(f"**Reporting period:** {report_start:%d %B %Y} to {report_end:%d %B %Y}")
        st.markdown("#### Management overview")
        summary_col1, summary_col2, summary_col3 = st.columns(3)
        summary_col1.metric("Sales recorded", f"£{period_sales_total:,.0f}")
        summary_col2.metric("Sales vs target", f"{period_achievement:.1f}%", delta=f"£{period_variance:,.0f}")
        summary_col3.metric("Event bookings", len(report_events))

        summary_col4, summary_col5, summary_col6 = st.columns(3)
        summary_col4.metric("Items at/below minimum stock", low_stock_count)
        summary_col5.metric("Open improvement actions", open_actions)
        summary_col6.metric("Completed improvement actions", completed_actions)

        review_col1, review_col2 = st.columns(2)
        review_col1.metric("Google reviews in sample", review_sample_count)
        review_col2.metric(
            "Average sample rating",
            f"{review_sample_average:.1f} / 5" if review_sample_average is not None else "No sample yet"
        )

        st.divider()
        st.markdown("#### Management observations")
        observations = []
        if period_sales.empty:
            observations.append("No sales records are available for the selected reporting period.")
        elif period_variance >= 0:
            observations.append(f"Sales were £{period_variance:,.0f} above the combined target for the selected period.")
        else:
            observations.append(f"Sales were £{abs(period_variance):,.0f} below the combined target for the selected period.")
        observations.append(f"{low_stock_count} stock item(s) are at or below their recorded minimum level.")
        observations.append(f"{open_actions} improvement action(s) remain open and {completed_actions} are marked completed.")
        observations.append(f"{len(report_events)} event booking(s) fall within the selected reporting period.")
        if review_sample_average is not None:
            observations.append(
                f"The manually collected Google review sample contains {review_sample_count} "
                f"review(s), with an average sample rating of {review_sample_average:.1f}/5."
            )
        else:
            observations.append("No manually collected Google reviews fall within the selected reporting period.")
        for observation in observations:
            st.markdown(f"- {observation}")

        st.divider()
        st.markdown("#### Download management report")
        report_summary = pd.DataFrame([
            {"Metric": "Report start date", "Value": report_start.isoformat()},
            {"Metric": "Report end date", "Value": report_end.isoformat()},
            {"Metric": "Sales", "Value": round(period_sales_total, 2)},
            {"Metric": "Sales target", "Value": round(period_target_total, 2)},
            {"Metric": "Sales variance", "Value": round(period_variance, 2)},
            {"Metric": "Target achievement percent", "Value": round(period_achievement, 1)},
            {"Metric": "Event bookings in period", "Value": len(report_events)},
            {"Metric": "Low stock items", "Value": low_stock_count},
            {"Metric": "Open improvement actions", "Value": open_actions},
            {"Metric": "Completed improvement actions", "Value": completed_actions},
            {"Metric": "Google reviews in sample", "Value": review_sample_count},
            {"Metric": "Average Google review sample rating", "Value": round(review_sample_average, 2) if review_sample_average is not None else "Not available"}
        ])

        summary_csv = report_summary.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Management Summary (CSV)",
            data=summary_csv,
            file_name=f"unilytics_management_summary_{report_start}_{report_end}.csv",
            mime="text/csv"
        )

        with st.expander("Download supporting datasets"):
            export_options = {
                "Sales for selected period": (period_sales, "unilytics_period_sales.csv"),
                "Stock records": (report_stock, "unilytics_stock_records.csv"),
                "Event bookings in selected period": (report_events, "unilytics_period_events.csv"),
                "Improvement actions": (report_actions, "unilytics_improvement_actions.csv"),
                "Google review sample for selected period": (report_reviews, "unilytics_google_review_sample.csv")
            }
            for label, (export_df, filename) in export_options.items():
                st.download_button(
                    f"Download {label}",
                    data=export_df.to_csv(index=False).encode("utf-8"),
                    file_name=filename,
                    mime="text/csv",
                    key=f"download_{filename}"
                )

        st.caption("Sales figures are illustrative sample data. Stock, event and improvement records are local prototype records. Google review details are manually entered from a small sample of the public listing; they are not fetched live and the sample may not represent all reviews.")

    conn.close()
