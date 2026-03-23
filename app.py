import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

st.set_page_config(page_title="Customer Analytics Dashboard", layout="wide")

# LOAD DATA
df = pd.read_csv("customer_shopping_behavior.csv")

df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_")
    .str.replace("(", "")
    .str.replace(")", "")
)

df["customer_segment"] = np.where(
    df["previous_purchases"] <= 1, "New",
    np.where(df["previous_purchases"] <= 5, "Returning", "Loyal")
)

st.sidebar.title("Filters")

gender = st.sidebar.multiselect("Gender", df["gender"].unique(), df["gender"].unique())
category = st.sidebar.multiselect("Category", df["category"].unique(), df["category"].unique())
season = st.sidebar.multiselect("Season", df["season"].unique(), df["season"].unique())

df = df[
    (df["gender"].isin(gender)) &
    (df["category"].isin(category)) &
    (df["season"].isin(season))
]

page = st.sidebar.radio(
    "Navigation",
    ["Revenue Overview", "Customer Behaviour", "Product Insights"]
)

# ---------------- PAGE 1 ----------------
if page == "Revenue Overview":

    st.title("Revenue Overview")

    k1, k2, k3 = st.columns(3)
    k1.metric("Total Revenue", f"${df['purchase_amount_usd'].sum():,.0f}")
    k2.metric("Total Orders", df.shape[0])
    k3.metric("Average Order Value", f"${df['purchase_amount_usd'].mean():,.2f}")

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(df.groupby("gender")["purchase_amount_usd"].sum().reset_index(),
                     x="gender", y="purchase_amount_usd",
                     title="Revenue by Gender")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.pie(df, names="season", values="purchase_amount_usd",
                     hole=0.5, title="Revenue by Season")
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)

    with c3:
        fig = px.histogram(df, x="purchase_amount_usd",
                           title="Purchase Amount Distribution")
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        fig = px.bar(df.groupby("category")["purchase_amount_usd"].sum().reset_index(),
                     x="category", y="purchase_amount_usd",
                     title="Revenue by Category")
        st.plotly_chart(fig, use_container_width=True)

# ---------------- PAGE 2 ----------------
elif page == "Customer Behaviour":

    st.title("Customer Behaviour")

    c1, c2 = st.columns(2)

    with c1:
        fig = px.box(df, x="subscription_status", y="purchase_amount_usd",
                     title="Spend Distribution by Subscription")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.histogram(df, x="previous_purchases",
                           title="Repeat Purchase Distribution")
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)

    with c3:
        fig = px.bar(df.groupby("shipping_type")["purchase_amount_usd"].mean().reset_index(),
                     x="shipping_type", y="purchase_amount_usd",
                     title="Avg Spend by Shipping Type")
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        fig = px.bar(df["customer_segment"].value_counts().reset_index(),
                     x="customer_segment", y="count",
                     title="Customer Segments")
        st.plotly_chart(fig, use_container_width=True)

    # ⭐ SCATTER PLOT (IMPORTANT)
    fig = px.scatter(df,
                     x="age",
                     y="purchase_amount_usd",
                     color="subscription_status",
                     title="Age vs Purchase Amount Behaviour")
    st.plotly_chart(fig, use_container_width=True)

# ---------------- PAGE 3 ----------------
else:

    st.title("Product Insights")

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(
            df.groupby("item_purchased")["review_rating"]
            .mean()
            .sort_values(ascending=False)
            .head(5)
            .reset_index(),
            x="item_purchased",
            y="review_rating",
            title="Top Rated Products"
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.box(df, x="discount_applied", y="purchase_amount_usd",
                     title="Discount Impact")
        st.plotly_chart(fig, use_container_width=True)

    pivot = df.pivot_table(
        values="purchase_amount_usd",
        index="category",
        columns="season",
        aggfunc="sum"
    )

    fig = px.imshow(pivot, title="Revenue Heatmap Category vs Season")
    st.plotly_chart(fig, use_container_width=True)