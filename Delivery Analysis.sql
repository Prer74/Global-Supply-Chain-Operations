CREATE DATABASE apl_logistics;
USE apl_logistics;


SELECT DATABASE();

ALTER USER 'root'@'localhost'
IDENTIFIED BY 'Root123!';

SELECT COUNT(*) AS total_records
FROM delivery_analysis;


SELECT *
FROM delivery_analysis
LIMIT 5;

-- Step 1 — Delivery Performance Overview

SELECT
    COUNT(*) AS Total_Shipments,
    SUM(CASE
        WHEN `Delivery Classification` = 'On-Time' THEN 1
        ELSE 0
    END) AS On_Time_Shipments,
    SUM(CASE
        WHEN `Delivery Classification` = 'Delayed' THEN 1
        ELSE 0
    END) AS Delayed_Shipments,
    ROUND(
        100 * SUM(CASE
            WHEN `Delivery Classification` = 'On-Time' THEN 1
            ELSE 0
        END) / COUNT(*),
        2
    ) AS On_Time_Rate,
    ROUND(
        100 * SUM(CASE
            WHEN `Delivery Classification` = 'Delayed' THEN 1
            ELSE 0
        END) / COUNT(*),
        2
    ) AS Delay_Rate,
    ROUND(AVG(`Delivery Gap`), 2) AS Average_Delivery_Gap,
    ROUND(
        AVG(CASE
            WHEN `Delivery Gap` > 0 THEN `Delivery Gap`
        END),
        2
    ) AS Average_Delay_When_Delayed

FROM delivery_analysis;

-- Delay Risk Analysis

SELECT
    `Late_delivery_risk` AS Risk_Flag,
    COUNT(*) AS Shipment_Count,
    ROUND(
        100.0 * COUNT(*) / (SELECT COUNT(*) FROM delivery_analysis),
        2
    ) AS Risk_Percentage
FROM delivery_analysis
GROUP BY `Late_delivery_risk`
ORDER BY Risk_Flag DESC;

-- Shipping Mode Comparison.

SELECT
    `Shipping Mode`,
    COUNT(*) AS Total_Shipments,

    SUM(CASE
        WHEN `Delivery Classification` = 'Delayed' THEN 1
        ELSE 0
    END) AS Delayed_Shipments,

    ROUND(
        100.0 * SUM(CASE
            WHEN `Delivery Classification` = 'Delayed' THEN 1
            ELSE 0
        END) / COUNT(*),
        2
    ) AS Delay_Rate,

    ROUND(AVG(`Delivery Gap`), 2) AS Average_Delivery_Gap,

    ROUND(
        100.0 * SUM(CASE
            WHEN `Late_delivery_risk` = 0 THEN 1
            ELSE 0
        END) / COUNT(*),
        2
    ) AS SLA_Compliance_Rate

FROM delivery_analysis
GROUP BY `Shipping Mode`
ORDER BY Delay_Rate DESC;

-- Regional & Market Analysis

SELECT
    `Market`,
    COUNT(*) AS Total_Shipments,

    SUM(CASE
        WHEN `Delivery Classification` = 'Delayed' THEN 1
        ELSE 0
    END) AS Delayed_Shipments,

    ROUND(
        100.0 * SUM(CASE
            WHEN `Delivery Classification` = 'Delayed' THEN 1
            ELSE 0
        END) / COUNT(*),
        2
    ) AS Delay_Rate,

    ROUND(AVG(`Delivery Gap`), 2) AS Average_Delivery_Gap,

    ROUND(
        100.0 * SUM(CASE
            WHEN `Late_delivery_risk` = 1 THEN 1
            ELSE 0
        END) / COUNT(*),
        2
    ) AS Risk_Rate

FROM delivery_analysis
GROUP BY `Market`
ORDER BY Delay_Rate DESC;

-- Regional performance

SELECT
    `Order Region`,
    COUNT(*) AS Total_Shipments,

    SUM(CASE
        WHEN `Delivery Classification` = 'Delayed' THEN 1
        ELSE 0
    END) AS Delayed_Shipments,

    ROUND(
        100.0 * SUM(CASE
            WHEN `Delivery Classification` = 'Delayed' THEN 1
            ELSE 0
        END) / COUNT(*),
        2
    ) AS Delay_Rate,

    ROUND(AVG(`Delivery Gap`), 2) AS Average_Delivery_Gap,

    ROUND(
        100.0 * SUM(CASE
            WHEN `Late_delivery_risk` = 1 THEN 1
            ELSE 0
        END) / COUNT(*),
        2
    ) AS Risk_Rate

FROM delivery_analysis
GROUP BY `Order Region`
ORDER BY Delay_Rate DESC;