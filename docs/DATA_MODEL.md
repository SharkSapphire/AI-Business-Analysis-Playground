# 数据模型

本文档依据 `src/generators/` 中当前已实现的生成逻辑维护。现阶段已落地 7 张基础表和 1 张日度指标表。

## 数据关系

```text
Users（1）───（N）Orders（N）───（1）Products
  user_id              product_id
```

- `Orders.user_id` 关联 `Users.user_id`。
- `Orders.product_id` 关联 `Products.product_id`。
- 数据模拟时间范围为 `2024-01-01` 至 `2025-12-31`。

## Users（用户表）

- 生成器：`src/generators/user_generator.py`
- 默认输出：`data/raw/users.csv`
- 默认规模：10,000 行
- 数据粒度：一行代表一个用户
- 主键：`user_id`

| 字段 | 类型 | 说明 | 当前生成规则 |
| --- | --- | --- | --- |
| `user_id` | string | 用户唯一标识 | `U` + 6 位序号，如 `U000001` |
| `register_date` | datetime | 注册日期 | 2024-01-01 至 2025-12-31 随机生成 |
| `province` | string | 省份 | 根据城市映射生成 |
| `city` | string | 城市 | 杭州、上海、北京、深圳、广州、成都、南京、武汉 |
| `gender` | string | 性别 | 女、男、未知 |
| `age` | integer | 年龄 | 以 30 岁为中心生成，限制在 18–60 岁 |
| `device` | string | 注册设备 | iOS、Android、Web |
| `register_channel` | string | 注册渠道 | 自然流量、信息流广告、小红书、抖音、朋友推荐、搜索引擎 |
| `member_level` | string | 会员等级 | 普通用户、银卡、金卡、黑卡 |
| `is_active` | integer | 是否活跃 | `1` 表示活跃，`0` 表示不活跃 |

## Products（产品表）

- 生成器：`src/generators/product_generator.py`
- 默认输出：`data/raw/products.csv`
- 默认规模：20 行固定产品
- 数据粒度：一行代表一个产品
- 主键：`product_id`

| 字段 | 类型 | 说明 | 当前生成规则 |
| --- | --- | --- | --- |
| `product_id` | string | 产品唯一标识 | `P0001` 至 `P0020` |
| `product_name` | string | 产品名称 | 固定产品目录 |
| `category` | string | 产品类目 | 家居用品、数码配件、箱包、家用电器、运动户外 |
| `price` | decimal | 产品标价 | 固定价格，单位为元 |

当前产品目录包含 20 个固定产品，覆盖家居用品、数码配件、箱包、家用电器和运动户外 5 个类目。

## Orders（订单表）

- 生成器：`src/generators/order_generator_codex.py`
- 默认输出：`data/raw/orders.csv`
- 生成器默认规模：30,000 行；统一生成入口产出 120,000 行
- 数据粒度：一行代表一笔订单
- 主键：`order_id`
- 外键：`user_id`、`product_id`

| 字段 | 类型 | 说明 | 当前生成规则 |
| --- | --- | --- | --- |
| `user_id` | string | 下单用户标识 | 从传入的用户数据中抽样，关联 `Users.user_id` |
| `order_id` | string | 订单唯一标识 | `O` + 8 位序号，如 `O00000001` |
| `product_id` | string | 产品标识 | 从传入的产品数据中抽样；未传入时使用固定的 20 个产品 |
| `order_time` | datetime | 下单时间 | 2024-01-01 00:00:00 至 2025-12-31 23:59:59 |
| `amount` | decimal | 订单原始金额 | 对数正态分布生成，保留两位小数 |
| `discount` | decimal | 优惠金额 | 按 0%、5%、10%、15%、20% 或 30% 折扣率计算，不超过原始金额 |
| `payment_amount` | decimal | 实付金额 | `amount - discount` |
| `payment_status` | string | 支付状态 | `paid`、`pending`、`failed` |

退款不再混入支付状态，由 `Refunds` 独立记录。

## Calendar（日历表）

- 生成器：`src/generators/calendar_generator.py`
- 默认输出：`data/raw/calendar.csv`
- 默认规模：731 行
- 数据粒度：一行代表一个自然日
- 主键：`date`

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `date` | date | 日期 |
| `year` | integer | 年 |
| `quarter` | integer | 季度 |
| `month` | integer | 月份 |
| `week` | integer | ISO 周序号 |
| `weekday` | integer | 星期一至星期日对应 1–7 |
| `is_weekend` | integer | 是否周末 |
| `is_holiday` | integer | 是否为已配置节假日 |
| `holiday_name` | string | 节假日名称 |

## Business Events（业务事件表）

- 生成器：`src/generators/business_event_generator.py`
- 默认输出：`data/raw/business_events.csv`
- 默认规模：10 行固定事件
- 数据粒度：一行代表一个业务事件
- 主键：`event_id`

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `event_id` | string | 事件唯一标识 |
| `start_date` | date | 开始日期 |
| `end_date` | date | 结束日期 |
| `event_type` | string | 事件类型：营销、大促、故障、竞争或产品事件 |
| `event_name` | string | 事件名称 |
| `traffic_multiplier` | decimal | 对流量的影响系数 |
| `conversion_multiplier` | decimal | 对营销转化的影响系数 |
| `order_multiplier` | decimal | 对订单量的影响系数 |
| `refund_multiplier` | decimal | 对退款率的影响系数 |

## Traffic（流量表）

- 生成器：`src/generators/traffic_generator.py`
- 默认输出：`data/raw/traffic.csv`
- 默认规模：4,386 行（731 天 × 6 个渠道）
- 数据粒度：日期 × 渠道
- 联合主键：`date`、`channel`

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `date` | date | 日期 |
| `channel` | string | 流量渠道 |
| `pv` | integer | 页面浏览量 |
| `uv` | integer | 访问用户数 |
| `clicks` | integer | 点击数 |
| `cost` | decimal | 渠道成本 |

## Marketing（营销表）

- 生成器：`src/generators/marketing_generator.py`
- 默认输出：`data/raw/marketing.csv`
- 默认规模：3,655 行（731 天 × 5 个付费渠道）
- 数据粒度：日期 × 营销活动/渠道
- 联合主键：`date`、`campaign_id`

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `date` | date | 日期 |
| `campaign_id` | string | 营销活动标识 |
| `channel` | string | 投放渠道 |
| `budget` | decimal | 预算 |
| `spend` | decimal | 实际消耗 |
| `impressions` | integer | 曝光量 |
| `clicks` | integer | 点击数 |
| `conversions` | integer | 营销转化数 |

## Daily KPI（日度指标表）

- 生成器：`src/generators/daily_kpi_generator.py`
- 默认输出：`data/processed/daily_kpi.csv`
- 默认规模：731 行
- 数据粒度：一行代表一个自然日
- 主键：`date`

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `date` | date | 日期 |
| `order_count` | integer | 支付成功订单数 |
| `paying_users` | integer | 支付用户数 |
| `gmv` | decimal | 订单原始金额合计 |
| `revenue` | decimal | 实付金额合计 |
| `refund_orders` | integer | 截至 T+1 已通过的退款订单数 |
| `refund_amount` | decimal | 截至 T+1 已通过的退款金额 |
| `refund_adjusted_revenue_t1` | decimal | 收入扣除 T+1 已通过退款金额 |
| `payment_attempts` | integer | 支付尝试数 |
| `failed_payment_attempts` | integer | 支付失败尝试数 |
| `payment_failure_rate` | decimal | 支付失败尝试数 / 支付尝试数 |
| `attributed_revenue` | decimal | 非自然渠道营销归因收入 |
| `refund_adjusted_attributed_revenue` | decimal | 扣除已通过退款后的营销归因收入 |
| `pv` / `uv` / `clicks` | integer | 汇总流量指标 |
| `marketing_spend` | decimal | 营销消耗 |
| `marketing_conversions` | integer | 营销转化数 |
| `new_users` | integer | 新注册用户数 |
| `conversion_rate` | decimal | `order_count / uv` |
| `average_order_value` | decimal | `revenue / order_count` |
| `refund_rate` | decimal | `refund_orders / order_count` |
| `roi` | decimal | `refund_adjusted_attributed_revenue / marketing_spend` |
| `event_ids` | string | 当日关联事件 ID |
| `event_names` | string | 当日关联事件名称 |

## 生成特性

- 用户和订单生成器默认使用随机种子 `42`，相同输入可复现相同结果。
- CSV 文件使用 `utf-8-sig` 编码保存。
- 保存函数会自动创建不存在的父目录。

## Case 01 MVP 新增数据模型

### Payment Attempts（支付尝试表）

- 生成器：`src/generators/payment_attempt_generator.py`
- 默认输出：`data/raw/payment_attempts.csv`
- 当前规模：128,231 行
- 数据粒度：一行代表一次支付尝试；一个订单可以有多次支付尝试。
- 主键：`payment_attempt_id`
- 外键：`order_id`

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `payment_attempt_id` | string | 支付尝试唯一标识 |
| `order_id` | string | 关联订单 |
| `payment_start_time` | datetime | 发起支付时间 |
| `validation_time` | datetime | 支付校验时间 |
| `payment_result` | string | `success` 或 `failed` |
| `failure_reason` | string | 余额不足、网络问题、支付故障或其他；成功时为空 |
| `payment_success_time` | datetime | 支付成功时间；失败时为空 |

### Refunds（退款表）

- 生成器：`src/generators/refund_generator.py`
- 默认输出：`data/raw/refunds.csv`
- 当前规模：3,837 行
- 数据粒度：一行代表一笔订单的退款申请。
- MVP 限制：只支持整单全额退款，每个订单最多一次退款。
- 主键：`refund_id`
- 外键：`order_id`

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `refund_id` | string | 退款唯一标识 |
| `order_id` | string | 关联支付成功订单 |
| `refund_request_time` | datetime | 退款申请时间 |
| `refund_status` | string | `requested`、`approved` 或 `rejected` |
| `refund_approved_time` | datetime | 退款通过时间；未通过时为空 |
| `refund_amount` | decimal | 退款金额；通过时等于订单实付金额 |
| `refund_reason` | string | 退款原因 |

### Funnel Events（漏斗事件表）

- 生成器：`src/generators/funnel_event_generator.py`
- 默认输出：`data/raw/funnel_events.csv`
- 当前规模：717,200 行
- 数据粒度：一行代表用户的一次漏斗行为事件。
- 事件链路：浏览 → 点击商品 → 加入购物车/直接购买 → 确认订单 → 发起支付 → 支付成功。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `event_id` | string | 行为事件唯一标识 |
| `user_id` | string | 用户标识 |
| `session_id` | string | 访问会话标识 |
| `event_time` | datetime | 事件发生时间 |
| `event_name` | string | 漏斗节点名称 |
| `product_id` | string | 关联产品，可为空 |
| `order_id` | string | 关联订单，可为空 |
| `channel` | string | 访问渠道 |
| `campaign_id` | string | 营销活动，可为空 |

### Order Attribution（订单营销归因表）

- 生成器：`src/generators/order_attribution_generator.py`
- 默认输出：`data/processed/order_attribution.csv`
- 当前规模：108,969 行（与支付成功订单一一对应）
- 数据粒度：一行代表一笔订单的归因结果。
- MVP 规则：下单前 7 天内最后一次非自然渠道点击；一笔订单只归属一个渠道。
- 主键：`order_id`

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `order_id` | string | 订单标识 |
| `user_id` | string | 用户标识 |
| `attributed_channel` | string | 归因渠道，无有效付费触点时为 `organic` |
| `campaign_id` | string | 归因营销活动，可为空 |
| `touch_time` | datetime | 最终归因触点时间 |
| `order_time` | datetime | 订单时间 |
| `attribution_rule` | string | `last_non_organic_click_7d` |
| `attributed_revenue` | decimal | 支付成功订单实付金额 |
| `refund_adjusted_revenue` | decimal | 扣除已通过退款后的归因收入 |
