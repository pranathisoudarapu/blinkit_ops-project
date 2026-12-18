from generate_data import build_dataset
data = build_dataset()

def day_part(hour):
    if hour <= 10:
        return "Morning"
    elif hour <= 15:
        return "Afternoon"
    elif hour <= 20:
        return "Evening"
    else:
        return "Late night"

for hour in [6, 10, 11, 15, 16, 20, 21, 23]:
    print(hour, day_part(hour))

mismatch_count = 0

for order in data["orders"]:
    if order["day_part"] != day_part(order["order_hour"]):
        mismatch_count += 1

print("Mismatches:", mismatch_count)


#TASK2

cluster_lookup = {}

for cluster in data["clusters"]:
    cluster_lookup[cluster["cluster_id"]] = (cluster["cluster_name"],cluster["city"])

store_lookup = {}

for store in data["dark_stores"]:
    cluster_name, city = cluster_lookup[store["cluster_id"]]

    store_lookup[store["store_id"]] = (store["store_name"],cluster_name,city)


category_lookup = {}

for category in data["categories"]:
    category_lookup[category["category_id"]] = category["category_name"]


active_stores = set()

for order in data["orders"]:
    active_stores.add(order["store_id"])


print("\nStores with no orders:")

for store_id in store_lookup:
    if store_id not in active_stores:
        print(store_id, store_lookup[store_id])

print("\nTotal orders loaded:", len(data["orders"]))


#TASK3


def segment_stats(rows):

    n = len(rows)

    compliant = 0
    total_delivery = 0

    for order in rows:
        if order["delivery_minutes"] <= 10:
            compliant += 1

        total_delivery += order["delivery_minutes"]

    compliance_pct = (compliant / n) * 100

    mean_delivery = total_delivery / n

    
    variance_total = 0

    for order in rows:
        difference = order["delivery_minutes"] - mean_delivery
        variance_total += difference ** 2

    std_dev = (variance_total / n) ** 0.5

   
    frequency = {}

    for order in rows:
        time = order["delivery_minutes"]

        if time not in frequency:
            frequency[time] = 1
        else:
            frequency[time] += 1

    mode = None
    highest_count = 0

    for time in frequency:
        if frequency[time] > highest_count:
            highest_count = frequency[time]
            mode = time
        elif frequency[time] == highest_count and time < mode:
            mode = time

    return (n, compliance_pct, mean_delivery, std_dev, mode)


all_orders = data["orders"]

result = segment_stats(all_orders)

print("\nTask 3: Statistics for all orders")

print("Number of orders:", result[0])
print("Compliance percentage:", round(result[1], 1))
print("Mean delivery time:", round(result[2], 2))
print("Standard deviation:", round(result[3], 2))
print("Mode:", result[4])


disagreement_count = 0

for order in all_orders:
    if (order["delivery_minutes"] <= 10) != (order["within_10_min"] == 1):
        disagreement_count += 1

print("Flag disagreement count:", disagreement_count)


#TASK4


all_orders = data["orders"]

hour_groups = {}
cluster_groups = {}
category_groups = {}
daypart_groups = {}

for order in all_orders:
    hour = order["order_hour"]

    if hour not in hour_groups:
        hour_groups[hour] = []

    hour_groups[hour].append(order)

for order in all_orders:
    store_id = order["store_id"]
    cluster_name = store_lookup[store_id][1]

    if cluster_name not in cluster_groups:
        cluster_groups[cluster_name] = []

    cluster_groups[cluster_name].append(order)


for order in all_orders:
    category_name = category_lookup[order["category_id"]]

    if category_name not in category_groups:
        category_groups[category_name] = []

    category_groups[category_name].append(order)


for order in all_orders:
    part = day_part(order["order_hour"])

    if part not in daypart_groups:
        daypart_groups[part] = []

    daypart_groups[part].append(order)


def print_table(title, groups):

    print("\n", title)
    print("{:<30} {:<10} {:<15} {:<15} {:<15} {:<10}".format(
        "Segment", "Orders", "Compliance", "Mean", "Std Dev", "Mode"
    ))

    for segment in groups:
        result = segment_stats(groups[segment])

        print("{:<30} {:<10} {:<15.1f} {:<15.2f} {:<15.2f} {:<10}".format(
            str(segment),
            result[0],
            result[1],
            result[2],
            result[3],
            result[4]
        ))


print_table("HOUR TABLE", hour_groups)
print_table("CLUSTER TABLE", cluster_groups)
print_table("CATEGORY TABLE", category_groups)
print_table("DAY PART TABLE", daypart_groups)


lowest_hour = None
highest_hour = None

for hour in hour_groups:
    result = segment_stats(hour_groups[hour])

    if result[0] >= 100:
        if lowest_hour is None:
            lowest_hour = hour
            highest_hour = hour
        else:
            if result[1] < segment_stats(hour_groups[lowest_hour])[1]:
                lowest_hour = hour

            if result[1] > segment_stats(hour_groups[highest_hour])[1]:
                highest_hour = hour

print("\nLowest compliance hour:", lowest_hour)
print("Highest compliance hour:", highest_hour)


#TASK5


day_parts = ["Morning", "Afternoon", "Evening", "Late night"]

cell_groups = {}

for cluster in data["clusters"]:
    cluster_name = cluster["cluster_name"]

    for part in day_parts:
        cell_groups[(cluster_name, part)] = []


for order in all_orders:
    store_id = order["store_id"]
    cluster_name = store_lookup[store_id][1]
    part = day_part(order["order_hour"])

    cell = (cluster_name, part)

    cell_groups[cell].append(order)


print("\nALL 32 CELLS")

qualifying_cells = []
non_qualifying_cells = []

for cell in cell_groups:

    rows = cell_groups[cell]
    n = len(rows)

    if n > 0:
        result = segment_stats(rows)

        print(cell, result)

        if n >= 100:
            qualifying_cells.append(cell)
        else:
            non_qualifying_cells.append(cell)

    else:
        print(cell, "Orders: 0, Statistics: N/A")


print("\nNumber of qualifying cells:", len(qualifying_cells))


remaining_cells = qualifying_cells.copy()
bottlenecks = []

for rank in range(1, 4):

    lowest_cell = None
    lowest_compliance = None

    for cell in remaining_cells:
        result = segment_stats(cell_groups[cell])

        if lowest_compliance is None or result[1] < lowest_compliance:
            lowest_compliance = result[1]
            lowest_cell = cell

    if lowest_cell is not None:

        bottlenecks.append(lowest_cell)

        rows = cell_groups[lowest_cell]

        late_orders = 0

        for order in rows:
            if order["delivery_minutes"] > 10:
                late_orders += 1

        print("\nRank:", rank)
        print("Cell:", lowest_cell)
        print("Statistics:", segment_stats(rows))
        print("Late orders:", late_orders)

        remaining_cells.remove(lowest_cell)


worst_non_qualifying = None
worst_compliance = None

for cell in non_qualifying_cells:

    result = segment_stats(cell_groups[cell])

    if worst_compliance is None or result[1] < worst_compliance:
        worst_compliance = result[1]
        worst_non_qualifying = cell

print("\nLowest compliance non-qualifying cell:")

if worst_non_qualifying is not None:
    print("Cell:", worst_non_qualifying)
    print("Orders:", len(cell_groups[worst_non_qualifying]))
    print("Compliance:", round(worst_compliance, 1))
else:
    print("No non-qualifying cells with orders")


#TASK6


print("\nTASK 6: PYTHON RESULTS FOR SQL COMPARISON")

for rank, cell in enumerate(bottlenecks, start=1):

    rows = cell_groups[cell]
    result = segment_stats(rows)

    late_orders = 0

    for order in rows:
        if order["delivery_minutes"] > 10:
            late_orders += 1

    print("\nRank:", rank)
    print("Cell:", cell)
    print("Python orders:", result[0])
    print("Python compliance:", round(result[1], 1))
    print("Python late orders:", late_orders)



#TASK7

total_pick = 0
total_ride = 0

for order in all_orders:
    total_pick += order["pick_minutes"]
    total_ride += order["ride_minutes"]

overall_pick = total_pick / len(all_orders)
overall_ride = total_ride / len(all_orders)

print("\nOVERALL PICK MEAN:", round(overall_pick, 2))
print("OVERALL RIDE MEAN:", round(overall_ride, 2))


for cell in bottlenecks:

    rows = cell_groups[cell]
    n = len(rows)

    cell_pick = 0
    cell_ride = 0

    for order in rows:
        cell_pick += order["pick_minutes"]
        cell_ride += order["ride_minutes"]

    mean_pick = cell_pick / n
    mean_ride = cell_ride / n

    pick_excess = mean_pick - overall_pick
    ride_excess = mean_ride - overall_ride

    # Identify slow stage

    if pick_excess >= 0.5 and pick_excess > ride_excess:
        stage = "picking"

    elif ride_excess >= 0.5 and ride_excess > pick_excess:
        stage = "riding"

    else:
        stage = "neither"

    print("\nBottleneck Cell:", cell)
    print("Mean pick:", round(mean_pick, 2))
    print("Mean ride:", round(mean_ride, 2))
    print("Pick excess:", round(pick_excess, 2))
    print("Ride excess:", round(ride_excess, 2))
    print("Slow stage:", stage)

    cell_categories = {}

    for order in rows:

        category_name = category_lookup[order["category_id"]]

        if category_name not in cell_categories:
            cell_categories[category_name] = []

        cell_categories[category_name].append(order)

    category_driven = False

    print("\nCategory Analysis")

    for category in cell_categories:

        category_rows = cell_categories[category]

        if len(category_rows) >= 20:

            compliant = 0

            for order in category_rows:
                if order["delivery_minutes"] <= 10:
                    compliant += 1

            category_compliance = (compliant / len(category_rows)) * 100

            gap = segment_stats(rows)[1] - category_compliance

            print("\nCategory:", category)
            print("Orders:", len(category_rows))
            print("Compliance:", round(category_compliance, 1))
            print("Gap:", round(gap, 1))

            if gap >= 20:

                category_driven = True

                
                category_pick = 0

                for order in category_rows:
                    category_pick += order["pick_minutes"]

                category_mean_pick = category_pick / len(category_rows)

                
                other_pick = 0
                other_count = 0

                for order in rows:
                    if category_lookup[order["category_id"]] != category:
                        other_pick += order["pick_minutes"]
                        other_count += 1

                if other_count > 0:
                    other_mean_pick = other_pick / other_count
                else:
                    other_mean_pick = 0

                print("Category mean pick:", round(category_mean_pick, 2))
                print("Other orders mean pick:", round(other_mean_pick, 2))

    if category_driven:
        print("\nCategory-driven: Yes")
    else:
        print("\nCategory-driven: No")



#TASK8

print("\nTASK 8: WEEKLY DECLINE ANALYSIS")


def weekly_stats(rows, weeks):

    selected_orders = []

    for order in rows:
        if order["order_week"] in weeks:
            selected_orders.append(order)

    n = len(selected_orders)
    compliant = 0

    for order in selected_orders:
        if order["delivery_minutes"] <= 10:
            compliant += 1

    if n > 0:
        compliance = (compliant / n) * 100
    else:
        compliance = 0

    return n, compliance



bottleneck_set = set()

for cell in bottlenecks:
    bottleneck_set.add(cell)


# Get all cities

cities = []

for cluster in data["clusters"]:
    if cluster["city"] not in cities:
        cities.append(cluster["city"])


for city in cities:

    city_orders = []

    for order in all_orders:

        store_id = order["store_id"]
        store_city = store_lookup[store_id][2]

        if store_city == city:
            city_orders.append(order)

    other_orders = []

    for order in city_orders:

        store_id = order["store_id"]
        cluster_name = store_lookup[store_id][1]
        part = day_part(order["order_hour"])

        cell = (cluster_name, part)

        if cell not in bottleneck_set:
            other_orders.append(order)


    early = weekly_stats(city_orders, [1, 2])
    late = weekly_stats(city_orders, [7, 8])

    order_fall = early[0] - late[0]
    compliance_fall = early[1] - late[1]

    print("\nCITY:", city)
    print("\nALL ORDERS")

    print("Weeks 1-2 orders:", early[0])
    print("Weeks 1-2 compliance:", round(early[1], 1))

    print("Weeks 7-8 orders:", late[0])
    print("Weeks 7-8 compliance:", round(late[1], 1))

    print("Order fall:", order_fall)
    print("Compliance fall:", round(compliance_fall, 1))


    early_other = weekly_stats(other_orders, [1, 2])
    late_other = weekly_stats(other_orders, [7, 8])

    other_order_fall = early_other[0] - late_other[0]
    other_compliance_fall = early_other[1] - late_other[1]

    print("\nORDERS OUTSIDE THREE BOTTLENECK CELLS")

    print("Weeks 1-2 orders:", early_other[0])
    print("Weeks 1-2 compliance:", round(early_other[1], 1))

    print("Weeks 7-8 orders:", late_other[0])
    print("Weeks 7-8 compliance:", round(late_other[1], 1))

    print("Order fall:", other_order_fall)
    print("Compliance fall:", round(other_compliance_fall, 1))

