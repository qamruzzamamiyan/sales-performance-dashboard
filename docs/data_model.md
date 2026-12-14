# Star Schema
```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_SALES : places
    DIM_PRODUCT  ||--o{ FACT_SALES : sold_in
    DIM_LOCATION ||--o{ FACT_SALES : ships_to
    DIM_CUSTOMER {
      varchar customer_id PK
      varchar customer_name
      varchar segment
    }
    DIM_PRODUCT {
      number product_key PK
      varchar product_id
      varchar product_name
      varchar category
      varchar sub_category
    }
    DIM_LOCATION {
      number location_key PK
      varchar country
      varchar city
      varchar state
      varchar postal_code
      varchar region
    }
    FACT_SALES {
      number row_id PK
      varchar order_id
      date order_date
      date ship_date
      varchar ship_mode
      varchar customer_id FK
      number product_key FK
      number location_key FK
      number sales
    }
```
