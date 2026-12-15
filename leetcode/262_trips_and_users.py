"""
https://leetcode.cn/problems/trips-and-users/description/

表：Trips

+-------------+----------+
| Column Name | Type     |
+-------------+----------+
| id          | int      |
| client_id   | int      |
| driver_id   | int      |
| city_id     | int      |
| status      | enum     |
| request_at  | varchar  |
+-------------+----------+
id 是这张表的主键（具有唯一值的列）。
这张表中存所有出租车的行程信息。每段行程有唯一 id ，其中 client_id 和 driver_id 是 Users 表中 users_id 的外键。
status 是一个表示行程状态的枚举类型，枚举成员为(‘completed’, ‘cancelled_by_driver’, ‘cancelled_by_client’) 。

表：Users

+-------------+----------+
| Column Name | Type     |
+-------------+----------+
| users_id    | int      |
| banned      | enum     |
| role        | enum     |
+-------------+----------+
users_id 是这张表的主键（具有唯一值的列）。
这张表中存所有用户，每个用户都有一个唯一的 users_id ，role 是一个表示用户身份的枚举类型，枚举成员为 (‘client’, ‘driver’, ‘partner’) 。
banned 是一个表示用户是否被禁止的枚举类型，枚举成员为 (‘Yes’, ‘No’) 。

取消率 的计算方式如下：(被司机或乘客取消的非禁止用户生成的订单数量) / (非禁止用户生成的订单总数)。

编写解决方案找出 "2013-10-01" 至 "2013-10-03" 期间有 至少 一次行程的非禁止用户（乘客和司机都必须未被禁止）的 取消率。
非禁止用户即 banned 为 No 的用户，禁止用户即 banned 为 Yes 的用户。其中取消率 Cancellation Rate 需要四舍五入保留 两位小数 。

返回结果表中的数据 无顺序要求 。

结果格式如下例所示。



示例 1：

输入：
Trips 表：
+----+-----------+-----------+---------+---------------------+------------+
| id | client_id | driver_id | city_id | status              | request_at |
+----+-----------+-----------+---------+---------------------+------------+
| 1  | 1         | 10        | 1       | completed           | 2013-10-01 |
| 2  | 2         | 11        | 1       | cancelled_by_driver | 2013-10-01 |
| 3  | 3         | 12        | 6       | completed           | 2013-10-01 |
| 4  | 4         | 13        | 6       | cancelled_by_client | 2013-10-01 |
| 5  | 1         | 10        | 1       | completed           | 2013-10-02 |
| 6  | 2         | 11        | 6       | completed           | 2013-10-02 |
| 7  | 3         | 12        | 6       | completed           | 2013-10-02 |
| 8  | 2         | 12        | 12      | completed           | 2013-10-03 |
| 9  | 3         | 10        | 12      | completed           | 2013-10-03 |
| 10 | 4         | 13        | 12      | cancelled_by_driver | 2013-10-03 |
+----+-----------+-----------+---------+---------------------+------------+
Users 表：
+----------+--------+--------+
| users_id | banned | role   |
+----------+--------+--------+
| 1        | No     | client |
| 2        | Yes    | client |
| 3        | No     | client |
| 4        | No     | client |
| 10       | No     | driver |
| 11       | No     | driver |
| 12       | No     | driver |
| 13       | No     | driver |
+----------+--------+--------+
输出：
+------------+-------------------+
| Day        | Cancellation Rate |
+------------+-------------------+
| 2013-10-01 | 0.33              |
| 2013-10-02 | 0.00              |
| 2013-10-03 | 0.50              |
+------------+-------------------+
解释：
2013-10-01：
  - 共有 4 条请求，其中 2 条取消。
  - 然而，id=2 的请求是由禁止用户（user_id=2）发出的，所以计算时应当忽略它。
  - 因此，总共有 3 条非禁止请求参与计算，其中 1 条取消。
  - 取消率为 (1 / 3) = 0.33
2013-10-02：
  - 共有 3 条请求，其中 0 条取消。
  - 然而，id=6 的请求是由禁止用户发出的，所以计算时应当忽略它。
  - 因此，总共有 2 条非禁止请求参与计算，其中 0 条取消。
  - 取消率为 (0 / 2) = 0.00
2013-10-03：
  - 共有 3 条请求，其中 1 条取消。
  - 然而，id=8 的请求是由禁止用户发出的，所以计算时应当忽略它。
  - 因此，总共有 2 条非禁止请求参与计算，其中 1 条取消。
  - 取消率为 (1 / 2) = 0.50

"""

from enum import Enum
from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    select,
    text,
    func,
    case,
    ChunkedIteratorResult,
)
from sqlalchemy.orm import Session, Mapped, aliased, mapped_column
from db import Base, engine
from utils import print_tabulate_formatted_result, insert_data_and_commit


class StatusEnum(Enum):
    COMPLETED = "completed"
    CANCELLED_BY_DRIVER = "cancelled_by_driver"
    CANCELLED_BY_CLIENT = "cancelled_by_client"


class RoleEnum(Enum):
    CLIENT = "client"
    DRIVER = "driver"
    PARTNER = "partner"


class BannedEnum(Enum):
    YES = "Yes"
    NO = "No"


class Trips(Base):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.users_id"))
    driver_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.users_id"))
    city_id: Mapped[int] = mapped_column(Integer)
    status: Mapped[StatusEnum] = mapped_column()
    request_at: Mapped[str] = mapped_column(String(50))


class Users(Base):
    __tablename__ = "users"

    users_id: Mapped[int] = mapped_column(primary_key=True)
    banned: Mapped[BannedEnum] = mapped_column()
    role: Mapped[RoleEnum] = mapped_column()


Base.metadata.create_all(engine)


class Solution:
    def sql(self, session: Session) -> ChunkedIteratorResult:
        # SQLite 不支持 if判断，使用 case when
        sql = """
          select t.request_at as 'Day',
                round(
                    sum(
                        case
                            when t.status in ('cancelled_by_client', 'cancelled_by_driver') then 1
                            else 0
                        end
                    ) * 1.0 / count(*),
                    2
                ) as "Cancellation Rate"                
          from trips t
                  join users u on t.client_id = u.users_id
                  join users d on t.driver_id = d.users_id
          where request_at between '2013-10-01' and '2013-10-03' and u.banned = 'No' and d.banned = 'No'
          group by t.request_at
        """

        result = session.execute(text(sql))
        return result

    def orm(self, session: Session) -> ChunkedIteratorResult:
        u = aliased(Users)
        d = aliased(Users)

        cancelled_flag = case(
            (
                Trips.status.in_(
                    [
                        StatusEnum.CANCELLED_BY_CLIENT.value,
                        StatusEnum.CANCELLED_BY_DRIVER.value,
                    ]
                ),
                1,
            ),
            else_=0,
        )

        stmt = (
            select(
                Trips.request_at.label("Day"),
                func.round(
                    func.sum(cancelled_flag) * 1.0 / func.count(),
                    2,
                ).label("Cancellation Rate"),
            )
            .join(u, Trips.client_id == u.users_id)
            .join(d, Trips.driver_id == d.users_id)
            .where(
                Trips.request_at.between("2013-10-01", "2013-10-03"),
                u.banned == BannedEnum.NO.value,
                d.banned == BannedEnum.NO.value,
            )
            .group_by(Trips.request_at)
        )

        result = session.execute(stmt)
        return result


if __name__ == "__main__":
    with Session(engine) as session:
        trips = [
            {
                "client_id": "1",
                "driver_id": "10",
                "city_id": "1",
                "status": "completed",
                "request_at": "2013-10-01",
            },
            {
                "client_id": "2",
                "driver_id": "11",
                "city_id": "1",
                "status": "cancelled_by_driver",
                "request_at": "2013-10-01",
            },
            {
                "client_id": "3",
                "driver_id": "12",
                "city_id": "6",
                "status": "completed",
                "request_at": "2013-10-01",
            },
            {
                "client_id": "4",
                "driver_id": "13",
                "city_id": "6",
                "status": "cancelled_by_client",
                "request_at": "2013-10-01",
            },
            {
                "client_id": "1",
                "driver_id": "10",
                "city_id": "1",
                "status": "completed",
                "request_at": "2013-10-02",
            },
            {
                "client_id": "2",
                "driver_id": "11",
                "city_id": "6",
                "status": "completed",
                "request_at": "2013-10-02",
            },
            {
                "client_id": "3",
                "driver_id": "12",
                "city_id": "6",
                "status": "completed",
                "request_at": "2013-10-02",
            },
            {
                "client_id": "2",
                "driver_id": "12",
                "city_id": "12",
                "status": "completed",
                "request_at": "2013-10-03",
            },
            {
                "client_id": "3",
                "driver_id": "10",
                "city_id": "12",
                "status": "completed",
                "request_at": "2013-10-03",
            },
            {
                "client_id": "4",
                "driver_id": "13",
                "city_id": "12",
                "status": "cancelled_by_driver",
                "request_at": "2013-10-03",
            },
        ]

        users = [
            {"users_id": 1, "banned": "No", "role": "client"},
            {"users_id": 2, "banned": "Yes", "role": "client"},
            {"users_id": 3, "banned": "No", "role": "client"},
            {"users_id": 4, "banned": "No", "role": "client"},
            {"users_id": 10, "banned": "No", "role": "driver"},
            {"users_id": 11, "banned": "No", "role": "driver"},
            {"users_id": 12, "banned": "No", "role": "driver"},
            {"users_id": 13, "banned": "No", "role": "driver"},
        ]
        insert_data_and_commit(trips, Trips, session)
        insert_data_and_commit(users, Users, session)
        print_tabulate_formatted_result(result=Solution().sql(session))
