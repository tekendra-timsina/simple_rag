CREATE TABLE yellow_taxi_trips (
    VendorID INT,                      -- TPEP provider code
    tpep_pickup_datetime TIMESTAMP,    -- Date/time meter was engaged
    tpep_dropoff_datetime TIMESTAMP,   -- Date/time meter was disengaged
    passenger_count FLOAT,             -- Number of passengers
    trip_distance FLOAT,               -- Elapsed trip distance in miles
    RatecodeID FLOAT,                  -- Final rate code in effect
    store_and_fwd_flag VARCHAR(1),     -- Store and forward trip flag
    PULocationID INT,                  -- TLC Zone for pick up
    DOLocationID INT,                  -- TLC Zone for drop off
    payment_type INT,                  -- Payment method code
    fare_amount FLOAT,                 -- Metered fare
    extra FLOAT,                       -- Miscellaneous extras/surcharges
    mta_tax FLOAT,                     -- MTA tax
    tip_amount FLOAT,                  -- Credit card tip
    tolls_amount FLOAT,                -- Total tolls paid
    improvement_surcharge FLOAT,       -- Surcharge assessed at flag drop
    total_amount FLOAT,                -- Total amount charged
    congestion_surcharge FLOAT,        -- Congestion surcharge
    airport_fee FLOAT                  -- Airport fee (if applicable)
);