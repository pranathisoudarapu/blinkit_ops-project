# blinkit_ops-project
This project focuses on analysing eight weeks of Blinkit order data from Mumbai and Bengaluru to understand delivery delays and identify major operational bottlenecks. It uses Python and MySQL to study delivery compliance, store performance, order categories and weekly trends. The findings are used to identify areas that need improvement and suggest practical solutions to improve the 10-minute delivery target.

# Setup and reproduction

- Python version: Python 3.15.3
- MySQL version: MySQL 8.0.47 for Win64 on x86_64 (MySQL Community Server - GPL)

## FILES INCLUDED

| File Name | Purpose |
|---|---|
| `README.md` | Provides project information, analysis results and recommendations |
| `generate_data.py` | Generates sample Blinkit order data |
| `load_data.sql` | Loads the generated records into MySQL |
| `schema.sql` | Creates the required database and tables |
| `queries.sql` | Stores SQL queries used to analyse delivery performance |
| `analysis.py` | Performs data analysis and identifies delivery bottlenecks |

### Execution order

1. Run `python generate_data.py` to create `load_data.sql` with the simulated order data.
2. Run `schema.sql` in MySQL Workbench to set up the database and its four tables.
3. In that same Workbench session, select `blinkit_ops` as the default schema and execute `load_data.sql` to insert the records.
4. Execute the statements in `queries.sql` individually in MySQL Workbench to reproduce the SQL findings.
5. Run `python analysis.py` to regenerate the Python analysis, including delivery segments, compliance measures, bottleneck detection, stage and category comparisons, and week-by-week trends.

### Dataset generation

**Command:**

```
python generate_data.py
```

**Output (printed table counts):**

```
{'clusters': 8, 'dark_stores': 17, 'categories': 6, 'orders': 4947}

```

**Note:** Create the index from `queries.sql` a single time. On later runs, omit that statement if the index is already present.

**Self-check sums (query A3):**

| **total_delivery_minutes** | **total_order_value_inr** |
| -------------------------- | ------------------------- |
| 45822                      | 1826582                   |

---

# Part A

## A1 Schema (`schema.sql`)

**Query:**

    CREATE DATABASE blinkit_ops;
     USE blinkit_ops;

    CREATE TABLE clusters(
    cluster_id INT primary key AUTO_INCREMENT,
    cluster_name VARCHAR(40) NOT NULL,
    city VARCHAR(20) NOT NULL);

    CREATE TABLE dark_stores(
    store_id INT primary key AUTO_INCREMENT,
    store_name VARCHAR(40) NOT NULL,
    cluster_id INT,
    FOREIGN KEY (cluster_id) REFERENCES clusters(cluster_id) ON UPDATE CASCADE ON DELETE SET NULL,
    pickers_on_shift INT NOT NULL);

    CREATE TABLE categories(
    category_id INT primary key AUTO_INCREMENT,
    category_name VARCHAR(40) NOT NULL);

    CREATE TABLE orders (
    order_id int primary key AUTO_INCREMENT,
    
    store_id INT,
    FOREIGN KEY (store_id)
    REFERENCES dark_stores(store_id)
    ON UPDATE CASCADE
    ON DELETE SET NULL,
    
    category_id INT,
	FOREIGN KEY (category_id)REFERENCES categories(category_id)ON UPDATE CASCADE ON DELETE SET NULL,
    
    order_week INT NOT NULL,
    order_hour INT NOT NULL,
    pick_minutes INT NOT NULL,
    ride_minutes INT NOT NULL,
    delivery_minutes INT NOT NULL,
    within_10_min INT NOT NULL,
    order_value_inr INT NOT NULL,
    day_part VARCHAR(12) NOT NULL);


**Output (markdown table):**

| **object**                                               | **result**            |
| -------------------------------------------------------- | --------------------- |
| Database `blinkit_ops`                                   | created               |
| Tables `clusters`, `dark_stores`, `categories`, `orders` | created without error |

## A2 Generate and load

**Query / command:** `python generate_data.py`, then run `schema.sql`, then `load_data.sql` in the same MySQL Workbench session with `blinkit_ops` as the default schema (`load_data.sql` is committed and not edited).

**Output (markdown table):**

| **table**   | **rows loaded** |
| ----------- | --------------- |
| clusters    | 8               |
| dark_stores | 17              |
| categories  | 6               |
| orders      | 4947            |

## A3 Row counts and sums

**Query:**

     -- A3: row counts and checksum 
     SELECT COUNT(*) FROM clusters;
     SELECT COUNT(*) FROM dark_stores;
     SELECT COUNT(*) FROM categories;
     SELECT COUNT(*) FROM orders;

     SELECT SUM(delivery_minutes) AS total_delivery_minutes,
	   SUM(order_value_inr) AS total_order_value_inr
     FROM orders;
    ----

**Output (markdown table):**

| **table**   | **rows** |
| ----------- | -------- |
| clusters    | 8        |
| dark_stores | 17       |
| categories  | 6        |
| orders      | 4947     |

| **total_delivery_minutes** | **total_order_value_inr** |
| -------------------------- | ------------------------- |
| 45822                      | 1826582                   |


## A4a Orders whose store does not exist

**Query:**

```
-- A4a :
SELECT COUNT(*) AS missing_stores FROM orders o
LEFT JOIN dark_stores s
    ON o.store_id = s.store_id
WHERE s.store_id IS NULL;
```

**Output (markdown table):**

| **orders_with_missing_store** |
| ----------------------------- |
| 0                             |

All records are associated with a valid dark store; the check therefore finds no orders with a missing store reference.

## A4b Stores with their order counts (COUNT(orders.order_id))

**Query:**

```
-- A4b:
SELECT
    s.store_id,
    s.store_name,
    COUNT(o.order_id) AS order_count FROM dark_stores s
LEFT JOIN orders o
    ON s.store_id = o.store_id
GROUP BY s.store_id, s.store_name
ORDER BY order_count ASC;
```

**Output (markdown table):**

| **store_id** | **store_name**         | **order_count** |
| ------------ | ---------------------- | --------------- |
| 17           | Thane East Pilot DS-17 | 0               |
| 16           | Bannerghatta DS-16     | 197             |
| 8            | Mulund DS-8            | 206             |
| 7            | Thane West DS-7        | 241             |
| 15           | Electronic City DS-15  | 242             |
| 6            | Nerul DS-6             | 267             |
| 3            | Colaba DS-3            | 284             |
| 14           | MG Road DS-14          | 308             |
| 12           | Marathahalli DS-12     | 309             |
| 5            | Vashi DS-5             | 322             |
| 4            | Worli DS-4             | 331             |
| 11           | Whitefield DS-11       | 337             |
| 1            | Andheri West DS-1      | 339             |
| 10           | HSR Layout DS-10       | 352             |
| 13           | Indiranagar DS-13      | 378             |
| 2            | Bandra West DS-2       | 413             |
| 9            | Koramangala DS-9       | 421             |

**Thane East Pilot DS-17 (store_id 17)** is the only store without any orders. Adding the store-level counts gives 4,947, which agrees with the total number of records in `orders`.

## A4c Same query with COUNT(\*)

**Query:**

```
-- A4c:
SELECT
    s.store_id,
    s.store_name,
    COUNT(*) AS order_count FROM dark_stores s
LEFT JOIN orders o
    ON s.store_id = o.store_id
GROUP BY s.store_id, s.store_name
ORDER BY order_count ASC;

```

**Output (markdown table):**

| **store_id** | **store_name**         | **order_count** |
| ------------ | ---------------------- | --------------- |
| 17           | Thane East Pilot DS-17 | 1               |
| 16           | Bannerghatta DS-16     | 197             |
| 8            | Mulund DS-8            | 206             |
| 7            | Thane West DS-7        | 241             |
| 15           | Electronic City DS-15  | 242             |
| 6            | Nerul DS-6             | 267             |
| 3            | Colaba DS-3            | 284             |
| 14           | MG Road DS-14          | 308             |
| 12           | Marathahalli DS-12     | 309             |
| 5            | Vashi DS-5             | 322             |
| 4            | Worli DS-4             | 331             |
| 11           | Whitefield DS-11       | 337             |
| 1            | Andheri West DS-1      | 339             |
| 10           | HSR Layout DS-10       | 352             |
| 13           | Indiranagar DS-13      | 378             |
| 2            | Bandra West DS-2       | 413             |
| 9            | Koramangala DS-9       | 421             |

**Explanation.** A `LEFT JOIN` retains every row from `dark_stores`, including stores that have no matching order. For store 17, the join produces a placeholder row with NULL values in the order columns. `COUNT(*)` counts that row, which is why the result is 1. By contrast, `COUNT(orders.order_id)` ignores NULL values and reports the actual order count of 0.

## A5 Transaction demonstration

**Query:**

```
-- A5:              
START TRANSACTION;

SELECT COUNT(*) AS store16_week8_count FROM orders
WHERE store_id = 16 AND order_week = 8;

DELETE FROM orders
WHERE store_id = 16 AND order_week = 8;

SELECT COUNT(*) AS total_after_delete FROM orders;
ROLLBACK;

SELECT COUNT(*) AS total_orders
FROM orders;
```

**Output (markdown table):**

| **step**                                     | **count** |
| -------------------------------------------- | --------- |
| Orders of store 16 in week 8(before delete)  | 33        |
| Total orders after DELETE                    | 4914      |
| Total orders after ROLLBACK                  | 4947      |

The DELETE reduces the record count by 33. The subsequent `ROLLBACK` reverses that change and returns the table to its original total of 4,947 orders.

---

# Part B output

## Code and full output

**Code (`analysis.py`, opening two lines):** The script imports the dataset builder and creates the dataset directly. It does not require third-party packages or ask the user for input.

```
from generate_data import build_dataset
data = build_dataset()
```

**Command:** `python analysis.py`

**Output (full, unedited):**

```

==TASK:1==
6 Morning
10 Morning
11 Afternoon
15 Afternoon
16 Evening
20 Evening
21 Late night
23 Late night
Mismatches: 0

==TASK:2==
Stores with no orders:
17 ('Thane East Pilot DS-17', 'Thane-Mulund', 'Mumbai')

Total orders loaded: 4947

==TASK:3==
Task 3: Statistics for all orders
Number of orders: 4947
Compliance percentage: 76.7
Mean delivery time: 9.26
Standard deviation: 2.08
Mode: 9
Flag disagreement count: 0

==TASK:4==
 HOUR TABLE
Segment                        Orders     Compliance      Mean            Std Dev         Mode
16                             255        75.3            9.45            2.37            10
19                             559        73.2            9.43            2.25            9
20                             446        74.7            9.39            2.22            8
9                              391        73.9            9.32            2.19            9
8                              291        77.0            9.27            2.02            9
17                             273        74.7            9.49            2.35            8
12                             320        79.7            9.09            1.91            8
22                             170        82.9            8.99            1.77            9
13                             363        77.7            9.08            2.02            9
15                             190        81.6            9.14            1.65            9
18                             428        72.9            9.41            2.23            9
7                              116        86.2            8.84            1.60            10
11                             239        80.3            9.03            1.88            9
10                             222        76.6            9.35            2.04            9
21                             306        75.8            9.23            1.84            9
6                              61         77.0            8.95            1.79            9
14                             226        84.1            9.05            1.88            9
23                             91         71.4            9.30            1.95            9

 CLUSTER TABLE
Segment                        Orders     Compliance      Mean            Std Dev         Mode
Thane-Mulund                   447        75.2            9.32            1.90            9
Andheri-Bandra West            752        52.5            10.63           2.62            10
South Mumbai                   615        92.0            8.27            1.62            8
Electronic City-Bannerghatta   439        80.0            9.21            1.59            9
Whitefield-Marathahalli        646        67.2            9.85            2.08            9
Indiranagar-CBD                686        89.9            8.46            1.64            9
Koramangala-HSR                773        78.3            9.13            2.01            8
Navi Mumbai                    589        82.9            9.01            1.60            9

 CATEGORY TABLE
Segment                        Orders     Compliance      Mean            Std Dev         Mode
Fresh Produce                  1158       73.1            9.41            2.21            9
Dairy and Eggs                 923        77.4            9.24            2.03            9
Home and Cleaning              552        77.0            9.36            2.08            9
Personal Care                  523        80.7            9.10            2.01            9
Snacks and Beverages           1012       78.3            9.11            2.09            9
Staples and Grains             779        76.0            9.31            1.96            9

 DAY PART TABLE
Segment                        Orders     Compliance      Mean            Std Dev         Mode
Evening                        1961       73.9            9.43            2.27            9
Morning                        1081       76.8            9.24            2.04            9
Afternoon                      1338       80.3            9.08            1.90            9
Late night                     567        77.2            9.17            1.84            9

Lowest compliance hour: 18
Highest compliance hour: 7

==TASK:5==
ALL 32 CELLS
('Andheri-Bandra West', 'Morning') (166, 78.91566265060241, 9.0, 1.7664885869177993, 9)
('Andheri-Bandra West', 'Afternoon') (205, 81.95121951219512, 9.117073170731707, 1.6750540492225245, 10)
('Andheri-Bandra West', 'Evening') (294, 9.183673469387756, 13.040816326530612, 1.8252855559670327, 13)
('Andheri-Bandra West', 'Late night') (87, 79.3103448275862, 9.137931034482758, 1.7232181454630031, 9)
('South Mumbai', 'Morning') (125, 88.8, 8.464, 1.7136814173001935, 9)
('South Mumbai', 'Afternoon') (174, 94.82758620689656, 8.097701149425287, 1.5962223371976714, 8)
('South Mumbai', 'Evening') (260, 91.92307692307692, 8.257692307692308, 1.5905183182566816, 8)
('South Mumbai', 'Late night') (56, 91.07142857142857, 8.446428571428571, 1.545958358073709, 9)
('Navi Mumbai', 'Morning') (122, 84.42622950819673, 9.073770491803279, 1.4995520248376975, 9)
('Navi Mumbai', 'Afternoon') (158, 80.37974683544303, 9.170886075949367, 1.6116389879646238, 8)
('Navi Mumbai', 'Evening') (238, 82.77310924369748, 8.96218487394958, 1.6018105090796757, 9)
('Navi Mumbai', 'Late night') (71, 85.91549295774648, 8.71830985915493, 1.6460203701403215, 9)
('Thane-Mulund', 'Morning') (110, 80.0, 9.10909090909091, 1.597415267608923, 9)
('Thane-Mulund', 'Afternoon') (111, 82.88288288288288, 8.981981981981981, 1.671067965050942, 9)
('Thane-Mulund', 'Evening') (177, 85.31073446327684, 8.898305084745763, 1.6123981008847839, 9)
('Thane-Mulund', 'Late night') (49, 10.204081632653061, 12.081632653061224, 1.6392722961651591, 11)
('Koramangala-HSR', 'Morning') (172, 88.37209302325581, 8.790697674418604, 1.5258720653324882, 9)
('Koramangala-HSR', 'Afternoon') (214, 59.813084112149525, 9.985981308411215, 2.5804422064752863, 8)
('Koramangala-HSR', 'Evening') (293, 83.61774744027304, 8.77815699658703, 1.7336069884403291, 8)
('Koramangala-HSR', 'Late night') (94, 85.1063829787234, 8.936170212765957, 1.427753112324053, 8)
('Whitefield-Marathahalli', 'Morning') (151, 23.841059602649008, 11.900662251655628, 2.2160013116147685, 12)
('Whitefield-Marathahalli', 'Afternoon') (174, 79.3103448275862, 9.224137931034482, 1.6263961653675147, 9)
('Whitefield-Marathahalli', 'Evening') (247, 80.97165991902834, 9.263157894736842, 1.5687932607285486, 10)
('Whitefield-Marathahalli', 'Late night') (74, 81.08108108108108, 9.094594594594595, 1.4719808213251828, 9)
('Indiranagar-CBD', 'Morning') (156, 92.3076923076923, 8.294871794871796, 1.5368046633541437, 8)
('Indiranagar-CBD', 'Afternoon') (177, 90.96045197740112, 8.548022598870057, 1.618819071400498, 9)
('Indiranagar-CBD', 'Evening') (271, 89.66789667896678, 8.44649446494465, 1.6624506981471976, 8)
('Indiranagar-CBD', 'Late night') (82, 84.14634146341463, 8.609756097560975, 1.772115296316361, 8)
('Electronic City-Bannerghatta', 'Morning') (79, 82.27848101265823, 9.215189873417721, 1.6510133909549745, 9)
('Electronic City-Bannerghatta', 'Afternoon') (125, 76.0, 9.344, 1.6253196608667475, 9)
('Electronic City-Bannerghatta', 'Evening') (181, 81.76795580110497, 9.104972375690608, 1.5785256511318058, 9)
('Electronic City-Bannerghatta', 'Late night') (54, 79.62962962962963, 9.24074074074074, 1.4264068453075338, 9)

Number of qualifying cells: 23

Rank: 1
Cell: ('Andheri-Bandra West', 'Evening')
Statistics: (294, 9.183673469387756, 13.040816326530612, 1.8252855559670327, 13)
Late orders: 267

Rank: 2
Cell: ('Whitefield-Marathahalli', 'Morning')
Statistics: (151, 23.841059602649008, 11.900662251655628, 2.2160013116147685, 12)
Late orders: 115

Rank: 3
Cell: ('Koramangala-HSR', 'Afternoon')
Statistics: (214, 59.813084112149525, 9.985981308411215, 2.5804422064752863, 8)
Late orders: 86

Lowest compliance non-qualifying cell:
Cell: ('Thane-Mulund', 'Late night')
Orders: 49
Compliance: 10.2

==TASK:6==
TASK 6: PYTHON RESULTS FOR SQL COMPARISON

Rank: 1
Cell: ('Andheri-Bandra West', 'Evening')
Python orders: 294
Python compliance: 9.2
Python late orders: 267

Rank: 2
Cell: ('Whitefield-Marathahalli', 'Morning')
Python orders: 151
Python compliance: 23.8
Python late orders: 115

Rank: 3
Cell: ('Koramangala-HSR', 'Afternoon')
Python orders: 214
Python compliance: 59.8
Python late orders: 86

==TASK:7==
OVERALL PICK MEAN: 3.86
OVERALL RIDE MEAN: 5.4

Bottleneck Cell: ('Andheri-Bandra West', 'Evening')
Mean pick: 7.59
Mean ride: 5.45
Pick excess: 3.73
Ride excess: 0.05
Slow stage: picking

Category Analysis

Category: Fresh Produce
Orders: 71
Compliance: 9.9
Gap: -0.7

Category: Home and Cleaning
Orders: 36
Compliance: 13.9
Gap: -4.7

Category: Staples and Grains
Orders: 44
Compliance: 9.1
Gap: 0.1

Category: Dairy and Eggs
Orders: 46
Compliance: 6.5
Gap: 2.7

Category: Personal Care
Orders: 36
Compliance: 11.1
Gap: -1.9

Category: Snacks and Beverages
Orders: 61
Compliance: 6.6
Gap: 2.6

Category-driven: No

Bottleneck Cell: ('Whitefield-Marathahalli', 'Morning')
Mean pick: 3.58
Mean ride: 8.32
Pick excess: -0.28
Ride excess: 2.92
Slow stage: riding

Category Analysis

Category: Fresh Produce
Orders: 37
Compliance: 29.7
Gap: -5.9

Category: Dairy and Eggs
Orders: 34
Compliance: 20.6
Gap: 3.3

Category: Snacks and Beverages
Orders: 34
Compliance: 20.6
Gap: 3.3

Category-driven: No

Bottleneck Cell: ('Koramangala-HSR', 'Afternoon')
Mean pick: 4.83
Mean ride: 5.16
Pick excess: 0.97
Ride excess: -0.25
Slow stage: picking

Category Analysis

Category: Personal Care
Orders: 20
Compliance: 95.0
Gap: -35.2

Category: Home and Cleaning
Orders: 25
Compliance: 76.0
Gap: -16.2

Category: Snacks and Beverages
Orders: 42
Compliance: 88.1
Gap: -28.3

Category: Fresh Produce
Orders: 71
Compliance: 8.5
Gap: 51.4
Category mean pick: 7.52
Other orders mean pick: 3.49

Category: Dairy and Eggs
Orders: 32
Compliance: 90.6
Gap: -30.8

Category: Staples and Grains
Orders: 24
Compliance: 75.0
Gap: -15.2

Category-driven: Yes

==TASK:8==
TASK 8: WEEKLY DECLINE ANALYSIS

CITY: Mumbai

ALL ORDERS
Weeks 1-2 orders: 574
Weeks 1-2 compliance: 80.8
Weeks 7-8 orders: 639
Weeks 7-8 compliance: 66.7
Order fall: -65
Compliance fall: 14.2

ORDERS OUTSIDE THREE BOTTLENECK CELLS
Weeks 1-2 orders: 512
Weeks 1-2 compliance: 87.7
Weeks 7-8 orders: 547
Weeks 7-8 compliance: 77.5
Order fall: -35
Compliance fall: 10.2

CITY: Bengaluru

ALL ORDERS
Weeks 1-2 orders: 562
Weeks 1-2 compliance: 84.9
Weeks 7-8 orders: 698
Weeks 7-8 compliance: 72.6
Order fall: -136
Compliance fall: 12.2

ORDERS OUTSIDE THREE BOTTLENECK CELLS
Weeks 1-2 orders: 475
Weeks 1-2 compliance: 89.1
Weeks 7-8 orders: 590
Weeks 7-8 compliance: 78.0
Order fall: -115
Compliance fall: 11.1

```

## Task results as markdown tables

### Task 1: day parts

**Code:** The `day_part(hour)` function assigns a time-of-day label through conditional branches. A loop then checks each order's stored label against the value calculated from its hour.

**Output (markdown table):**

| **hour** | **day_part(hour)** |
| -------- | ------------------ |
| 6        | Morning            |
| 10       | Morning            |
| 11       | Afternoon          |
| 15       | Afternoon          |
| 16       | Evening            |
| 20       | Evening            |
| 21       | Late night         |
| 23       | Late night         |

**Validation:** No records have a mismatch between the stored `day_part` and the label calculated by `day_part(order_hour)`.

### Task 2: look-ups and the store with no orders

**Code:** Lookup dictionaries map store IDs to their store, cluster, and city details, and category IDs to category names. The script also builds a set of store IDs present in the orders, then checks which stores are absent from that set.

**Output (markdown table):**

| **store_id** | **store_name**         | **cluster**  | **city** |
| ------------ | ---------------------- | ------------ | -------- |
| 17           | Thane East Pilot DS-17 | Thane-Mulund | Mumbai   |

Total orders loaded: **4947**.

### Task 3: statistics for all orders

**Code:** The `segment_stats(rows)` function calculates the number of orders, compliance percentage, average delivery time, standard deviation, and mode. Here it is run across the complete dataset.

**Output (markdown table):**

| **n** | **compliance_pct** | **mean_delivery** | **std_dev** | **mode** |
| ----- | ------------------ | ----------------- | ----------- | -------- |
| 4947  | 76.7               | 9.26              | 2.08        | 9        |

**Validation:** The calculated on-time indicator agrees with `within_10_min` for every order.

### Task 4: segment tables

**Code:** The orders are collected into groups by hour, cluster, category, and day part. Each group is summarised with `segment_stats` and displayed using `str.format`. The hour, cluster, and category results are shown in the full output above and correspond to SQL queries C2, C3, and C4.

**Output (markdown table), by day part:**

| **segment** | **orders** | **compliance %** | **mean** | **std** | **mode** |
| ----------- | ---------- | ---------------- | -------- | ------- | -------- |
| Afternoon   | 1338       | 80.3             | 9.08     | 1.90    | 9        |
| Evening     | 1961       | 73.9             | 9.43     | 2.27    | 9        |
| Late night  | 567        | 77.2             | 9.17     | 1.84    | 9        |
| Morning     | 1081       | 76.8             | 9.24     | 2.04    | 9        |

Considering only hours with 100 or more orders, hour **18 (72.9%)** has the lowest compliance, while hour **7 (86.2%)** has the highest.

### Task 5: cells and the three bottleneck patterns

**Code:** The script organises orders into 32 `(cluster_name, day_part)` groups. It repeatedly selects the qualifying group with the weakest compliance to identify the three main bottlenecks, then counts the late orders in each one.

**Output (markdown table):**

| **rank** | **cluster**             | **day part** | **orders** | **compliance %** | **late orders** |
| -------- | ----------------------- | ------------ | ---------- | ---------------- | --------------- |
| 1        | Andheri-Bandra West     | Evening      | 294        | 9.2              | 267             |
| 2        | Whitefield-Marathahalli | Morning      | 151        | 23.8             | 115             |
| 3        | Koramangala-HSR         | Afternoon    | 214        | 59.8             | 86              |

Of the 32 groups, **23 meet the minimum threshold of 100 orders**. The weakest group below that threshold is **Thane-Mulund, Late night**, with 49 orders and 10.2% compliance; it is not included in the ranked bottlenecks because its volume is too small.

### Task 6: reconciliation with SQL

**Query:** The SQL comparison uses C5 for order volumes and compliance and C9 for late-order totals. The corresponding Python values are taken from Task 5.

**Output (markdown table):**

| **cell**                         | **orders (Python)** | **orders (SQL)** | **compliance % (Python)** | **compliance % (SQL)** | **late orders (Python)** | **late orders (SQL)** | **match** |
| -------------------------------- | ------------------- | ---------------- | ------------------------- | ---------------------- | ------------------------ | --------------------- | --------- |
| Andheri-Bandra West, Evening     | 294                 | 294              | 9.2                       | 9.2                    | 267                      | 267                   | yes       |
| Whitefield-Marathahalli, Morning | 151                 | 151              | 23.8                      | 23.8                   | 115                      | 115                   | yes       |
| Koramangala-HSR, Afternoon       | 214                 | 214              | 59.8                      | 59.8                   | 86                       | 86                    | yes       |

The Python breakdowns by hour, cluster, and category agree with C2, C3, and C4. Every displayed group has the same order count, compliance percentage, and average delivery time in both analyses.

### Task 7: which stage is slow, and is a category responsible

**Code:** For each bottleneck, the script compares average picking and riding times with the network averages (3.86 and 5.40 minutes). It labels the slower stage using conditional logic and a 0.5-minute threshold. Category differences are evaluated only where a category has at least 20 orders; a pattern is marked category-driven when the compliance gap reaches 20 percentage points.

**Output (markdown table):**

| **pattern**                      | **mean pick** | **pick excess** | **mean ride** | **ride excess** | **slow stage** | **category-driven** |
| -------------------------------- | ------------- | --------------- | ------------- | --------------- | -------------- | ------------------- |
| Andheri-Bandra West, Evening     | 7.59          | +3.73           | 5.45          | +0.05           | picking        | no                  |
| Whitefield-Marathahalli, Morning | 3.58          | −0.28           | 8.32          | +2.92           | riding         | no                  |
| Koramangala-HSR, Afternoon       | 4.83          | +0.97           | 5.16          | −0.25           | picking        | yes                 |

In the one category-driven bottleneck, Fresh Produce compliance is just 8.5%, a 51.4-point gap. Its average picking time is **7.52** minutes, compared with **3.49** minutes for the remaining orders in that group.

### Task 8: weeks 1-2 versus weeks 7-8

**Code:** For each city, the script calculates order volume and compliance in weeks 1–2 and weeks 7–8. It performs this comparison for the full dataset and again after excluding the three identified bottleneck groups; the decline is the earlier compliance rate minus the later rate.

**Output (markdown table):**

| **city**  | **version**                | **weeks 1-2 orders** | **weeks 1-2 compliance %** | **weeks 7-8 orders** | **weeks 7-8 compliance %** | **fall** |
| --------- | -------------------------- | -------------------- | -------------------------- | -------------------- | -------------------------- | -------- |
| Mumbai    | all orders                 | 574                  | 80.8                       | 639                  | 66.7                       | 14.2     |
| Mumbai    | outside the three patterns | 512                  | 87.7                       | 547                  | 77.5                       | 10.2     |
| Bengaluru | all orders                 | 562                  | 84.9                       | 698                  | 72.6                       | 12.2     |
| Bengaluru | outside the three patterns | 475                  | 89.1                       | 590                  | 78.0                       | 11.1     |

---

# Part C

The SQL statements used for this section are available in `queries.sql` and carry the matching query labels.

## C1 By city

**Query:**

```
-- C1

SELECT c.city,
    COUNT(o.order_id) AS orders,
    ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
    ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id
GROUP BY c.city
ORDER BY c.city;
```

**Output (markdown table):**

| **city**  | **orders** | **compliance_pct** | **avg_delivery_minutes** |
| --------- | ---------- | ------------------ | ------------------------ |
| Mumbai    | 2403       | 74.3               | 9.39                     |
| Bengaluru | 2544       | 78.9               | 9.15                     |

## C2 By hour

**Query:**

```
-- C2

SELECT order_hour,
    COUNT(order_id) AS orders,
    ROUND(100.0 * SUM(within_10_min) / COUNT(*), 1) AS compliance_pct,
    ROUND(AVG(delivery_minutes), 2) AS avg_delivery_minutes FROM orders
GROUP BY order_hour
ORDER BY order_hour;
```

**Output (markdown table):**

| **order_hour** | **orders** | **compliance_pct** | **avg_delivery_minutes** |
| -------------- | ---------- | ------------------ | ------------------------ |
| 6              | 61         | 77.0               | 8.95                     |
| 7              | 116        | 86.2               | 8.84                     |
| 8              | 291        | 77.0               | 9.27                     |
| 9              | 391        | 73.9               | 9.32                     |
| 10             | 222        | 76.6               | 9.35                     |
| 11             | 239        | 80.3               | 9.03                     |
| 12             | 320        | 79.7               | 9.09                     |
| 13             | 363        | 77.7               | 9.08                     |
| 14             | 226        | 84.1               | 9.05                     |
| 15             | 190        | 81.6               | 9.14                     |
| 16             | 255        | 75.3               | 9.45                     |
| 17             | 273        | 74.7               | 9.49                     |
| 18             | 428        | 72.9               | 9.41                     |
| 19             | 559        | 73.2               | 9.43                     |
| 20             | 446        | 74.7               | 9.39                     |
| 21             | 306        | 75.8               | 9.23                     |
| 22             | 170        | 82.9               | 8.99                     |
| 23             | 91         | 71.4               | 9.30                     |

## C3 By cluster

**Query:**

```
-- C3

SELECT c.cluster_name,c.city,
    COUNT(o.order_id) AS orders,
    ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
    ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id
GROUP BY c.cluster_name, c.city
ORDER BY compliance_pct ASC;

```

**Output (markdown table):**

| **cluster_name**             | **city**  | **orders** | **compliance_pct** | **avg_delivery_minutes** |
| ---------------------------- | --------- | ---------- | ------------------ | ------------------------ |
| Andheri-Bandra West          | Mumbai    | 752        | 52.5               | 10.63                    |
| Whitefield-Marathahalli      | Bengaluru | 646        | 67.2               | 9.85                     |
| Thane-Mulund                 | Mumbai    | 447        | 75.2               | 9.32                     |
| Koramangala-HSR              | Bengaluru | 773        | 78.3               | 9.13                     |
| Electronic City-Bannerghatta | Bengaluru | 439        | 80.0               | 9.21                     |
| Navi Mumbai                  | Mumbai    | 589        | 82.9               | 9.01                     |
| Indiranagar-CBD              | Bengaluru | 686        | 89.9               | 8.46                     |
| South Mumbai                 | Mumbai    | 615        | 92.0               | 8.27                     |

## C4 By category

**Query:**

```
-- C4
SELECT cat.category_name, COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
       ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN categories cat ON o.category_id = cat.category_id
GROUP BY cat.category_name
ORDER BY compliance_pct ASC;
```

**Output (markdown table):**

| **category_name**    | **orders** | **compliance_pct** | **avg_delivery_minutes** |
| -------------------- | ---------- | ------------------ | ------------------------ |
| Fresh Produce        | 1158       | 73.1               | 9.41                     |
| Staples and Grains   | 779        | 76.0               | 9.31                     |
| Home and Cleaning    | 552        | 77.0               | 9.36                     |
| Dairy and Eggs       | 923        | 77.4               | 9.24                     |
| Snacks and Beverages | 1012       | 78.3               | 9.11                     |
| Personal Care        | 523        | 80.7               | 9.10                     |

## C5 Three bottleneck patterns

**Query:**

```
-- C5

WITH cell_stats AS (
    SELECT c.cluster_name,o.day_part,
        COUNT(o.order_id) AS orders,
        ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct FROM orders o
JOIN dark_stores ds
        ON o.store_id = ds.store_id
JOIN clusters c
        ON ds.cluster_id = c.cluster_id
GROUP BY c.cluster_name, o.day_part
HAVING COUNT(o.order_id) >= 100),

ranked_cells AS (
    SELECT cluster_name,day_part,orders,compliance_pct,
        RANK() OVER (ORDER BY compliance_pct ASC) AS rnk FROM cell_stats)

SELECT cluster_name,day_part,orders,compliance_pct,rnk FROM ranked_cells 
WHERE rnk <= 3
ORDER BY rnk;

```

**Output (markdown table):**

| **cluster_name**        | **day_part** | **orders** | **compliance_pct** | **rnk** |
| ----------------------- | ------------ | ---------- | ------------------ | ------- |
| Andheri-Bandra West     | Evening      | 294        | 9.2                | 1       |
| Whitefield-Marathahalli | Morning      | 151        | 23.8               | 2       |
| Koramangala-HSR         | Afternoon    | 214        | 59.8               | 3       |

## C6 Worst cluster in each city

**Query:**

```
-- C6

WITH cluster_stats AS (
    SELECT c.city,c.cluster_name,
        COUNT(o.order_id) AS orders,
        ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct FROM orders o
    JOIN dark_stores ds
        ON o.store_id = ds.store_id
    JOIN clusters c
        ON ds.cluster_id = c.cluster_id
GROUP BY c.city, c.cluster_name),

ranked_clusters AS (
    SELECT city,cluster_name,orders,compliance_pct,
        RANK() OVER (PARTITION BY city ORDER BY compliance_pct ASC) AS rnk FROM cluster_stats
)

SELECT city,cluster_name,orders,compliance_pct FROM ranked_clusters
WHERE rnk = 1
ORDER BY city;
```

**Output (markdown table):**

| **city**  | **cluster_name**        | **orders** | **compliance_pct** |
| --------- | ----------------------- | ---------- | ------------------ |
| Bengaluru | Whitefield-Marathahalli | 646        | 67.2               |
| Mumbai    | Andheri-Bandra West     | 752        | 52.5               |

## C7 Stores far below the network

Network-wide compliance is 76.7%. The condition in this query therefore selects stores whose compliance is more than 20 percentage points lower than the network rate, meaning below 56.7%.

**Query:**

```
-- C7

WITH store_stats AS (
    SELECT ds.store_id,ds.store_name,
        COUNT(o.order_id) AS orders,
        ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct FROM orders o
    JOIN dark_stores ds
        ON o.store_id = ds.store_id
GROUP BY ds.store_id, ds.store_name)

SELECT store_id,store_name,orders,compliance_pct FROM store_stats
WHERE compliance_pct < (
    SELECT
        100.0 * SUM(within_10_min) / COUNT(*) FROM orders
) - 20
ORDER BY compliance_pct ASC;
```

**Output (markdown table):**

| **store_id** | **store_name**    | **orders** | **compliance_pct** |
| ------------ | ----------------- | ---------- | ------------------ |
| 1            | Andheri West DS-1 | 339        | 52.2               |
| 2            | Bandra West DS-2  | 413        | 52.8               |

## C8 Weekly trend

**Query:**

```
-- C8

SELECT c.city,o.order_week,
    COUNT(o.order_id) AS orders,
    ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id
GROUP BY c.city, o.order_week
ORDER BY c.city, o.order_week;
```

**Output (markdown table):**

| **city**  | **order_week** | **orders** | **compliance_pct** |
| --------- | -------------- | ---------- | ------------------ |
| Bengaluru | 1              | 273        | 85.0               |
| Bengaluru | 2              | 289        | 84.8               |
| Bengaluru | 3              | 296        | 83.1               |
| Bengaluru | 4              | 302        | 78.5               |
| Bengaluru | 5              | 339        | 80.2               |
| Bengaluru | 6              | 347        | 77.2               |
| Bengaluru | 7              | 343        | 72.6               |
| Bengaluru | 8              | 355        | 72.7               |
| Mumbai    | 1              | 287        | 83.6               |
| Mumbai    | 2              | 287        | 78.0               |
| Mumbai    | 3              | 297        | 75.8               |
| Mumbai    | 4              | 308        | 75.6               |
| Mumbai    | 5              | 288        | 74.7               |
| Mumbai    | 6              | 297        | 74.7               |
| Mumbai    | 7              | 317        | 62.8               |
| Mumbai    | 8              | 322        | 70.5               |

## C9 Where the late orders are

**Query:**

```
-- C9

SELECT c.cluster_name,o.day_part,
    COUNT(o.order_id) AS late_orders,
    SUM(o.order_value_inr) AS late_order_value_inr FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id
WHERE o.delivery_minutes > 10
GROUP BY c.cluster_name, o.day_part
ORDER BY late_orders DESC
LIMIT 3;
```

**Output (markdown table):**

| **cluster_name**        | **day_part** | **late_orders** | **late_order_value_inr** |
| ----------------------- | ------------ | --------------- | ------------------------ |
| Andheri-Bandra West     | Evening      | 267             | 100062                   |
| Whitefield-Marathahalli | Morning      | 115             | 39178                    |
| Koramangala-HSR         | Afternoon    | 86              | 28377                    |

### C9b Total late orders

**Query:**

```
-- C9b

SELECT
    COUNT(*) AS total_late_orders FROM orders
WHERE delivery_minutes > 10;
```

**Output (markdown table):**

| **total_late_orders** |
| --------------------- |
| 1155                  |

## C10 Index choice

### C10(a) Distinct counts and selectivity

**Query:**

```
-- C10(a)

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT order_id) AS order_id_distinct,
    COUNT(DISTINCT store_id) AS store_id_distinct,
    COUNT(DISTINCT category_id) AS category_id_distinct,
    COUNT(DISTINCT order_hour) AS order_hour_distinct,
    COUNT(DISTINCT day_part) AS day_part_distinct
FROM orders;
```

**Output (markdown table):**

| **total_rows** | **d_order_id** | **d_store_id** | **d_category_id** | **d_order_hour** | **d_day_part** |
| -------------- | -------------- | -------------- | ----------------- | ---------------- | -------------- |
| 4947           | 4947           | 16             | 6                 | 18               | 4              |

**Selectivity (distinct ÷ 4947):**

| **column**  | **distinct values** | **selectivity** |
| ----------- | ------------------- | --------------- |
| order_id    | 4947                | 1.0000          |
| store_id    | 16                  | 0.0032          |
| category_id | 6                   | 0.0012          |
| order_hour  | 18                  | 0.0036          |
| day_part    | 4                   | 0.0008          |

Among store_id, category_id, order_hour and day_part, day_part has the lowest selectivity (0.0008, only 4 distinct values over 4947 rows). A low-selectivity column is a poor stand-alone index because each value matches a large share of the table, so MySQL would still read many rows and gain little over a full scan. store_id (0.0032) and order_hour (0.0036) also have low selectivity, so the composite index in (b) is justified by the pair's combined use in filters, not by either column alone.

### C10(b) Composite index

**Query:**

```
-- C10(b)

CREATE INDEX idx_orders_store_hour
ON orders (store_id, order_hour);
SHOW INDEX FROM orders;
```

\--The `CREATE INDEX` statement was executed once to create the composite index. If the query file is run again, skip this statement if the index already exists to avoid a duplicate-index error.

**Output (markdown table):**

| **Key_name**          | **Seq_in_index** | **Column_name** |
| --------------------- | ---------------- | --------------- |
| idx_orders_store_hour | 1                | store_id        |
| idx_orders_store_hour | 2                | order_hour      |

`SHOW INDEX` also lists the PRIMARY key and the index MySQL created on `category_id` for its foreign key; only the two rows above are required.

### C10(c) Which filters the index serves

**Query:**

```
-- C10(c)
 
SELECT * FROM orders
WHERE store_id = 5;

SELECT * FROM orders
WHERE store_id = 5 AND order_hour = 19;

SELECT * FROM orders
WHERE order_hour = 19;
```

`idx_orders_store_hour` is on (`store_id`, `order_hour`). A composite index is used from left to right: a filter can use the index efficiently only if it includes the leftmost column, `store_id`, and then continues with `order_hour`.

**Output (markdown table):**

| **query**                                                     | **columns in the filter** | **can the index serve the filter efficiently?** | **why**                                                                                                                                                                                      |
| ------------------------------------------------------------- | ------------------------- | ----------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `SELECT * FROM orders WHERE store_id = 5`                     | store_id                  | **Yes**                                         | The filter uses the leftmost column of the index, so MySQL can go straight to the store_id = 5 entries.                                                                                      |
| `SELECT * FROM orders WHERE store_id = 5 AND order_hour = 19` | store_id, order_hour      | **Yes, most efficiently**                       | Both columns are used in index order (store_id first, then order_hour), so the index narrows the search to exactly the matching entries.                                                     |
| `SELECT * FROM orders WHERE order_hour = 19`                  | order_hour                | **No**                                          | The filter skips the leading column store_id. The index is ordered by store_id first, so order_hour alone cannot be searched efficiently, and MySQL would scan the table or the whole index. |

---

# D1 — Diagnosis

## Pattern table

The percentage contribution of each pattern is calculated by dividing its late-order count by the network total of 1,155 late orders (from C9b), then multiplying by 100.

**Output (markdown table):**

| **rank** | **cluster**             | **city**  | **day part** | **orders** | **compliance %** | **late orders** | **share of all late orders (%)** | **slow stage** | **category-driven** |
| -------- | ----------------------- | --------- | ------------ | ---------- | ---------------- | --------------- | -------------------------------- | -------------- | ------------------- |
| 1        | Andheri-Bandra West     | Mumbai    | Evening      | 294        | 9.2              | 267             | 23.1                             | picking        | no                  |
| 2        | Whitefield-Marathahalli | Bengaluru | Morning      | 151        | 23.8             | 115             | 10.0                             | riding         | no                  |
| 3        | Koramangala-HSR         | Bengaluru | Afternoon    | 214        | 59.8             | 86              | 7.4                              | picking        | yes                 |

Combined, these three groups contain 659 of the 4,947 orders (13.3%), yet account for 468 of the 1,155 late deliveries (40.5%).

## Hypothesis tests

### H1: the delay comes from one stage only

- **Hypothesis:** Each of the three identified bottlenecks is primarily affected by a single delivery stage.
- **Test:** Use Task 7 in Part B (`analysis.py`) to compare each pattern's picking and riding times with the overall averages of 3.86 and 5.40 minutes.
- **Numbers:** The picking-time differences are +3.73, −0.28, and +0.97 minutes; the riding-time differences are +0.05, +2.92, and −0.25 minutes.

**Output (Numbers, markdown table):**

| **pattern**                      | **pick excess (min)** | **ride excess (min)** | **stage with excess ≥ 0.5** | **verdict** |
| -------------------------------- | --------------------- | --------------------- | --------------------------- | ----------- |
| Andheri-Bandra West, Evening     | +3.73                 | +0.05                 | picking only                | Confirmed   |
| Whitefield-Marathahalli, Morning | −0.28                 | +2.92                 | riding only                 | Confirmed   |
| Koramangala-HSR, Afternoon       | +0.97                 | −0.25                 | picking only                | Confirmed   |

- **Verdict:** **Confirmed** across all three groups: in every case, only one stage exceeds its overall average by at least 0.5 minute.

The results point to in-store picking delays in two groups and a rider-journey delay in the other. Improvement efforts should therefore address the specific stage identified for each group.

### H2: Fresh Produce is slow in every cluster

- **Hypothesis:** Fresh Produce has a delivery-performance problem across all clusters rather than being affected in only one location.
- **Test:** Run the `-- D1-H2` statement in `queries.sql`, excluding the Koramangala-HSR Afternoon bottleneck from the comparison.
- **Numbers:** Once Koramangala-HSR Afternoon is excluded, Fresh Produce records 1,087 orders at 77.4% compliance. The other categories record 3,646 orders at the same 77.4% rate, leaving a 0.0-point difference.

**Query:**

```
-- D1-H2: Fresh Produce vs all other orders

SELECT
CASE
WHEN cat.category_name = 'Fresh Produce'
THEN 'Fresh Produce'
ELSE 'All other orders'
END AS order_group,

COUNT(*) AS orders,

ROUND(100.0 * SUM(o.within_10_min) / COUNT(*),1) AS compliance_pct
FROM orders o
JOIN categories cat
    ON o.category_id = cat.category_id
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id

WHERE NOT (c.cluster_name = 'Koramangala-HSR' AND o.day_part = 'Afternoon')

GROUP BY
CASE
WHEN cat.category_name = 'Fresh Produce'
THEN 'Fresh Produce'
ELSE 'All other orders'
END
ORDER BY order_group;

```

**Output (Numbers, markdown table):**

| **group**            | **orders** | **compliance_pct** |
| -------------------- | ---------- | ------------------ |
| All other categories | 3646       | 77.4               |
| Fresh Produce        | 1087       | 77.4               |

- **Verdict:** **Rejected.** The measured gap is 0.0 percentage points, which is below the 2-point threshold.

After removing the Koramangala-HSR Afternoon group, Fresh Produce performs at the same compliance level as the other categories. Its lower overall result of 73.1% is therefore associated with that specific bottleneck, rather than a network-wide category issue.

### H3: the three patterns explain the fall between weeks 1-2 and weeks 7-8

- **Hypothesis:** The three selected bottleneck groups account for the decline in compliance from weeks 1–2 to weeks 7–8 in both cities.
- **Test:** Compare the city-level results in Task 8 of Part B (`analysis.py`).
- **Numbers:** Even after excluding the three groups, compliance decreases by 10.2 percentage points in Mumbai and 11.1 percentage points in Bengaluru.

**Output (Numbers, markdown table):**

| **city**  | **weeks 1-2 → 7-8, all orders** | **fall (all)** | **weeks 1-2 → 7-8, outside the three patterns** | **fall (outside)** | **points of the fall that disappear** |
| --------- | ------------------------------- | -------------- | ----------------------------------------------- | ------------------ | ------------------------------------- |
| Mumbai    | 80.8% → 66.7%                   | 14.2           | 87.7% → 77.5%                                   | 10.2               | 4.0                                   |
| Bengaluru | 84.9% → 72.6%                   | 12.2           | 89.1% → 78.0%                                   | 11.1               | 1.1                                   |

The decline calculations use the underlying unrounded percentages. As a result, a calculated fall may differ by 0.1 percentage point from subtracting the rounded values displayed in the table.

- **Verdict:** **Rejected** in both cities. The remaining declines are 10.2 points in Mumbai and 11.1 points in Bengaluru, each greater than the 5-point limit.

Excluding the three bottlenecks reduces the observed decline by only 4.0 points in Mumbai and 1.1 points in Bengaluru. Since a substantial drop remains in both cities, the broader deterioration requires a separate investigation beyond these three targeted actions.

## Diagnosis summary

Three cell-level bottlenecks account for 40.5% of all late orders (468 of 1,155) while holding only 13.3% of orders (659 of 4,947). (1) Andheri-Bandra West, Evening: 9.2% compliance; the delay is in picking (+3.73 minutes over the network mean); no category is responsible. (2) Whitefield-Marathahalli, Morning: 23.8% compliance; the delay is on the rider's journey (+2.92 minutes); no category is responsible. (3) Koramangala-HSR, Afternoon: 59.8% compliance; picking is slow (+0.97 minutes), driven by Fresh Produce, which is 8.5% compliant in that cell with mean pick 7.52 minutes against 3.49 for the cell's other orders. Fresh Produce is not slow elsewhere (77.4% against 77.4%). The three patterns do not explain the whole decline: outside them, compliance still fell 10.2 points in Mumbai and 11.1 in Bengaluru between weeks 1-2 and 7-8.

---

# D2 — Dashboard specification

The proposed dashboard is titled **Regional Ops Review** and is organised into four sheets. This section documents the design only; no dashboard has been created or published.

## Sheet 1: Weekly compliance by city

- **Chart type:** Line chart
- **Fields:**

| **field**      | **role**           |
| -------------- | ------------------ |
| order_week     | Dimension          |
| city           | Dimension (colour) |
| compliance_pct | Measure            |

- **Horizontal axis:** order_week (1 to 8). **Vertical axis:** compliance_pct. **Colour:** city (one line per city).
- **Query:** C8 (see Part C).

**Output (values displayed, markdown table):**

| **order_week** | **Mumbai** | **Bengaluru** |
| -------------- | ---------- | ------------- |
| 1              | 83.6       | 85.0          |
| 2              | 78.0       | 84.8          |
| 3              | 75.8       | 83.1          |
| 4              | 75.6       | 78.5          |
| 5              | 74.7       | 80.2          |
| 6              | 74.7       | 77.2          |
| 7              | 62.8       | 72.6          |
| 8              | 70.5       | 72.7          |

- **Conclusion:** Both cities show a decline across the eight-week period: Mumbai moves from 83.6% to 70.5%, while Bengaluru shifts from 85.0% to 72.7%. This indicates a continuing downward pattern rather than an isolated weak week.

## Sheet 2: Compliance by hour

- **Chart type:** Bar chart
- **Fields:**

| **field**      | **role**  |
| -------------- | --------- |
| order_hour     | Dimension |
| compliance_pct | Measure   |

- **Horizontal axis:** order_hour. **Vertical axis:** compliance_pct. **Colour:** none (single colour).
- **Query:** C2 (see Part C).

**Output (values displayed, markdown table):**

| **order_hour** | **compliance_pct** |
| -------------- | ------------------ |
| 6              | 77.0               |
| 7              | 86.2               |
| 8              | 77.0               |
| 9              | 73.9               |
| 10             | 76.6               |
| 11             | 80.3               |
| 12             | 79.7               |
| 13             | 77.7               |
| 14             | 84.1               |
| 15             | 81.6               |
| 16             | 75.3               |
| 17             | 74.7               |
| 18             | 72.9               |
| 19             | 73.2               |
| 20             | 74.7               |
| 21             | 75.8               |
| 22             | 82.9               |
| 23             | 71.4               |

- **Conclusion:** The hourly compliance range is 71.4%–86.2%, with no single hour showing an extreme collapse. Looking at hours alone therefore masks the more concentrated issues that become visible when cluster and day part are considered together.

## Sheet 3: Cluster by day-part heat map

- **Chart type:** Heat map
- **Fields:**

| **field**      | **role**                   |
| -------------- | -------------------------- |
| cluster_name   | Dimension (rows)           |
| day_part       | Dimension (columns)        |
| compliance_pct | Measure (colour intensity) |
| orders         | Measure (cell label)       |

- **Rows:** `cluster_name`. **Columns:** `day_part` (Morning, Afternoon, Evening, Late night). **Colour scale:** `compliance_pct`. **Cell label:** number of orders. An asterisk (\*) identifies cells containing fewer than 100 orders.
- **Query / data source:** the complete set of 32 cluster-by-day-part groups produced in Part B, Task 5 (`analysis.py`).

**Output (values displayed, markdown table; compliance % with order count in brackets; \* = fewer than 100 orders):**

| **cluster**                  | **Morning**    | **Afternoon**  | **Evening**   | **Late night** |
| ---------------------------- | -------------- | -------------- | ------------- | -------------- |
| Andheri-Bandra West          | 78.9 (166)     | 82.0 (205)     | **9.2 (294)** | 79.3 (87)\*    |
| Electronic City-Bannerghatta | 82.3 (79)\*    | 76.0 (125)     | 81.8 (181)    | 79.6 (54)\*    |
| Indiranagar-CBD              | 92.3 (156)     | 91.0 (177)     | 89.7 (271)    | 84.1 (82)\*    |
| Koramangala-HSR              | 88.4 (172)     | **59.8 (214)** | 83.6 (293)    | 85.1 (94)\*    |
| Navi Mumbai                  | 84.4 (122)     | 80.4 (158)     | 82.8 (238)    | 85.9 (71)\*    |
| South Mumbai                 | 88.8 (125)     | 94.8 (174)     | 91.9 (260)    | 91.1 (56)\*    |
| Thane-Mulund                 | 80.0 (110)     | 82.9 (111)     | 85.3 (177)    | 10.2 (49)\*    |
| Whitefield-Marathahalli      | **23.8 (151)** | 79.3 (174)     | 81.0 (247)    | 81.1 (74)\*    |

- **Conclusion:** Three groups with sufficient order volume stand out for particularly weak compliance: Andheri-Bandra West Evening, Whitefield-Marathahalli Morning, and Koramangala-HSR Afternoon. Thane-Mulund Late night records a lower 10.2% rate, but its 49 orders do not meet the 100-order inclusion requirement.

## Sheet 4: Where the late orders come from

- **Chart type:** Pie chart
- **Fields:**

| **field**                                          | **role**                   |
| -------------------------------------------------- | -------------------------- |
| segment (the three patterns and "All other cells") | Dimension (segment colour) |
| late_orders                                        | Measure (segment size)     |
| share of all late orders (%)                       | Measure (segment label)    |

- **Segments:** four categories. **Slice size:** `late_orders`. **Slice label:** percentage of all late orders represented by that segment.
- **Query:** Use C9 and C9b from Part C. The residual segment, "All other cells", is calculated as 1,155 − 468 = 687 late orders.

**Output (values displayed, markdown table):**

| **segment**                      | **late_orders** | **share of all late orders (%)** |
| -------------------------------- | --------------- | -------------------------------- |
| Andheri-Bandra West, Evening     | 267             | 23.1                             |
| Whitefield-Marathahalli, Morning | 115             | 10.0                             |
| Koramangala-HSR, Afternoon       | 86              | 7.4                              |
| All other cells                  | 687             | 59.5                             |

- **Conclusion:** Although these three groups account for only 13.3% of all orders, they contribute 40.5% of late deliveries. Addressing them first would therefore focus effort on a disproportionately large share of the delay problem.

---

# D3 — Prioritised fixes

Here, **B** represents the compliance percentage for all orders after the three bottleneck groups have been excluded.

**Query:**

```
-- D3-B: Baseline compliance outside three bottleneck patterns

SELECT
    COUNT(*) AS orders,
    ROUND(100.0 * SUM(o.within_10_min) / COUNT(*),1) AS compliance_pct
FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id

WHERE NOT (
    (c.cluster_name = 'Andheri-Bandra West'
        AND o.day_part = 'Evening')
    OR
    (c.cluster_name = 'Whitefield-Marathahalli'
        AND o.day_part = 'Morning')
    OR
    (c.cluster_name = 'Koramangala-HSR'
        AND o.day_part = 'Afternoon')
);



```

**Output (markdown table):**

| **orders** | **compliance_pct** |
| ---------- | ------------------ |
| 4288       | 84.0               |

**Calculation check:** Removing the three bottleneck groups leaves 4,288 orders: 4,947 − (294 + 151 + 214). Of these, 687 are late, leaving 3,601 compliant orders. Thus, B = 3,601 ÷ 4,288 × 100 = 83.9785447761%, or approximately 84.0%.

**Expected gain** estimates the number of late orders recovered over the eight-week period if a bottleneck reaches the outside-pattern benchmark. It is calculated as: orders in the group × (B − current compliance %) ÷ 100, rounded to the nearest whole order. The calculations below use unrounded compliance rates:

- Fix 1: 294 × (83.9785447761 − 9.1836734694) ÷ 100 = 219.8969, so **220**.
- Fix 2: 151 × (83.9785447761 − 23.8410596026) ÷ 100 = 90.8076, so **91**.
- Fix 3: 214 × (83.9785447761 − 59.8130841121) ÷ 100 = 51.7141, so **52**.

**Output (fixes table):**

| **priority** | **target cell**                              | **evidence**                                                                                                                                                                                                                                                                                                                                                                                                                                            | **concrete action**                                                                                                                                                                           | **target and expected gain**                                                                                                       | **effort**                                                                                                                                             | **side-effect or risk**                                                                                   | **how success will be verified**                                                                                                                                               |
| ------------ | -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1            | Andheri-Bandra West, Evening (Mumbai)        | The delay is inside the store. Orders spend 7.59 minutes on average in picking, which is 3.73 minutes more than the all-orders average of 3.86, while the ride time is almost normal (+0.05). No single category explains it, because the biggest category gap is only 2.7 points. Only 9.2% of its 294 orders arrive on time, so 267 are late. In C7, both of the cluster's stores, DS-1 and DS-2, sit at about 52% compliance, far below the network. | Add pickers at Andheri West DS-1 and Bandra West DS-2 for the 16:00 to 20:00 window, reallocating some shifts from the quieter morning hours.                                                 | Bring the cell up to B = 83.9785%. Expected gain: 294 × (83.9785 − 9.1837) ÷ 100 = 219.90, so about **220** late orders recovered. | High. This is the worst cell by a big margin, and fixing it means changing staffing in two stores, not a small tweak.                                  | If staff are moved out of the morning shift, morning picking in the same stores could become slower.      | Re-run C5 and check that this cell's compliance rises from 9.2% towards 84.0%. Re-run Part B task 7 and check that the mean pick time falls from 7.59 towards 3.86 minutes.    |
| 2            | Whitefield-Marathahalli, Morning (Bengaluru) | The delay is on the road. The average ride is 8.32 minutes, which is 2.92 minutes above the all-orders average of 5.40, and picking is normal (−0.28). It is not category-driven, as the biggest gap is only 3.3 points. Only 23.8% of its 151 orders are on time, so 115 are late.                                                                                                                                                                     | Add more riders in the cluster from 08:00 to 10:00, for example by starting rider shifts earlier or offering a morning incentive.                                                             | Bring the cell up to B = 83.9785%. Expected gain: 151 × (83.9785 − 23.8411) ÷ 100 = 90.81, so about **91** late orders recovered.  | Medium. Rider schedules and incentives can be changed fairly quickly and the stores themselves do not need to change.                                  | The extra morning riders may have little to do at other times of day, which raises the cost per delivery. | Re-run C5 and check that compliance for this cell rises from 23.8% towards 84.0%. Re-run Part B task 7 and check that the mean ride time falls from 8.32 towards 5.40 minutes. |
| 3            | Koramangala-HSR, Afternoon (Bengaluru)       | The delay is inside the store, and it is caused by one category. Fresh Produce orders are on time only 8.5% of the time in this cell, against 59.8% for the whole cell, a gap of 51.4 points. Their mean pick time is 7.52 minutes, against 3.49 minutes for the other orders in the cell. Fresh Produce is not slow in the rest of the network (77.4% against 77.4% in H2), so this is a local problem. The cell has 214 orders and 86 late ones.      | Change how Fresh Produce orders are picked in this cluster between 11:00 and 15:00. For example, assign a dedicated produce picker, or get popular produce items ready before the lunch rush. | Bring the cell up to B = 83.9785%. Expected gain: 214 × (83.9785 − 59.8131) ÷ 100 = 51.71, so about **52** late orders recovered.  | Medium. It is a process change for one category in one cluster and time window, but it still needs a dedicated produce picker during the lunch window. | A picker dedicated to produce could leave the other categories waiting longer at the same hours.          | Re-run C5 and check that this cell's compliance rises from 59.8% towards 84.0%. Re-run Part B task 7 and check that Fresh Produce compliance within the cell rises from 8.5%.  |

The actions are ranked by estimated impact: 220, 91, and 52 recovered late orders. If all three groups reach the benchmark compliance, the combined improvement would be approximately 363 fewer late orders across the eight weeks.
