# E-Hailing A/B Testing Dataset

## Data Dictionary

Below is the data dictionary for the generated dataset:

| Column Name              | Data Type | Description                                                                 |
|--------------------------|-----------|-----------------------------------------------------------------------------|
| `request_id`             | String    | Unique identifier for each ride request.                                   |
| `request_ts`             | Timestamp | Timestamp of the ride request.                                             |
| `city`                   | String    | City where the ride request was made.                                      |
| `pickup_lat`             | Float     | Latitude of the pickup location.                                           |
| `pickup_lon`             | Float     | Longitude of the pickup location.                                          |
| `rider_id`               | String    | Unique identifier for the rider.                                           |
| `driver_id`              | String    | Unique identifier for the driver (if accepted).                            |
| `platform`               | String    | Platform used for the request (e.g., Android, iOS).                        |
| `payment_method`         | String    | Payment method chosen (e.g., Cash, Card, E-Wallet).                        |
| `service_type`           | String    | Type of service requested (e.g., Bike, Car, CarPlus).                      |
| `weather`                | String    | Weather condition during the request (e.g., clear, cloudy, rain).          |
| `is_new_user`            | Integer   | Indicates if the rider is a new user (1 = Yes, 0 = No).                    |
| `cohort_week`            | String    | Cohort week of the rider.                                                  |
| `hour`                   | Integer   | Hour of the day when the request was made.                                 |
| `surge_multiplier`       | Float     | Surge multiplier applied to the fare.                                      |
| `distance_km`            | Float     | Distance of the ride in kilometers.                                        |
| `duration_min`           | Float     | Estimated duration of the ride in minutes.                                 |
| `eta_pred_min`           | Float     | Predicted ETA (Estimated Time of Arrival) in minutes.                      |
| `eta_actual_min`         | Float     | Actual ETA in minutes.                                                     |
| `wait_time_sec`          | Float     | Wait time until pickup in seconds (if accepted).                           |
| `quoted_fare_idr`        | Float     | Initial quoted fare in IDR.                                                |
| `quoted_fare_adj_idr`    | Float     | Adjusted quoted fare in IDR (after applying pricing variant adjustments).   |
| `discount_idr`           | Float     | Discount applied to the fare in IDR.                                       |
| `final_fare_idr`         | Float     | Final fare paid in IDR.                                                    |
| `accepted`               | Integer   | Indicates if the ride request was accepted (1 = Yes, 0 = No).              |
| `canceled_by`            | String    | Indicates who canceled the ride (e.g., no_driver, rider, driver, none).    |
| `completed`              | Integer   | Indicates if the ride was completed (1 = Yes, 0 = No).                     |
| `rating`                 | Float     | Rider's rating for the ride (if completed).                                |
| `variant_pricing`        | String    | Pricing variant assigned to the rider (e.g., A, B).                        |
| `variant_incentive`      | String    | Incentive variant assigned to the request (e.g., Control, Test).           |
| `platform_revenue_idr`   | Float     | Revenue earned by the platform in IDR.                                     |
| `gb`                     | Float     | Alias for `final_fare_idr`.                                                |
| `take_rate`              | Float     | Platform's commission rate.                                                |

## Notes
- The dataset simulates realistic ride request data for an e-hailing business.
- Variables like `surge_multiplier`, `quoted_fare_adj_idr`, and `wait_time_sec` are influenced by factors such as weather, time of day, and experimental variants.
- Experimental variants (`variant_pricing` and `variant_incentive`) are randomized to simulate A/B testing conditions.