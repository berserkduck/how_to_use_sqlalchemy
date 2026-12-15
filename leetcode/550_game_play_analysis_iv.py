"""
https://leetcode.cn/problems/game-play-analysis-iv/description/

Table: Activity

+--------------+---------+
| Column Name  | Type    |
+--------------+---------+
| player_id    | int     |
| device_id    | int     |
| event_date   | date    |
| games_played | int     |
+--------------+---------+
（player_id，event_date）是此表的主键（具有唯一值的列的组合）。
这张表显示了某些游戏的玩家的活动情况。
每一行是一个玩家的记录，他在某一天使用某个设备注销之前登录并玩了很多游戏（可能是 0）。

编写解决方案，报告在首次登录的第二天再次登录的玩家的 比率，四舍五入到小数点后两位。换句话说，你需要计算从首次登录后的第二天登录的玩家数量，并将其除以总玩家数。

结果格式如下所示：



示例 1：

输入：
Activity table:
+-----------+-----------+------------+--------------+
| player_id | device_id | event_date | games_played |
+-----------+-----------+------------+--------------+
| 1         | 2         | 2016-03-01 | 5            |
| 1         | 2         | 2016-03-02 | 6            |
| 2         | 3         | 2017-06-25 | 1            |
| 3         | 1         | 2016-03-02 | 0            |
| 3         | 4         | 2018-07-03 | 5            |
+-----------+-----------+------------+--------------+
输出：
+-----------+
| fraction  |
+-----------+
| 0.33      |
+-----------+
解释：
只有 ID 为 1 的玩家在第一天登录后才重新登录，所以答案是 1/3 = 0.33

"""

from sqlalchemy import String, Integer, select, text, func, ChunkedIteratorResult
from sqlalchemy.orm import Session, Mapped, aliased, mapped_column
from db import Base, engine
from utils import print_tabulate_formatted_result, insert_data_and_commit


class Activity(Base):
    __tablename__ = "activity"

    player_id: Mapped[int] = mapped_column(primary_key=True)
    device_id: Mapped[int] = mapped_column(Integer)
    event_date: Mapped[str] = mapped_column(String(20), primary_key=True)
    games_played: Mapped[int] = mapped_column(Integer)


Base.metadata.create_all(engine)


class Solution:
    def sql(self, session: Session) -> ChunkedIteratorResult:
        """
        1. first_login 子查询取出每位玩家的首次登录日期
        2. 左外连接活动表，连接条件为“首次登录日期的第二天”
        3. count(a.player_id) 为次日再次登录的玩家数，count(*) 为总玩家数

        SQLite 的日期处理函数：date(日期, '+1 day')
        """
        sql = """
            with first_login as (
                select
                    player_id,
                    min(event_date) as first_date
                from Activity
                group by player_id
            )
            select round(
                count(a.player_id) * 1.0 / count(*),
                2
            ) as fraction
            from first_login f
                left join Activity a
                    on a.player_id = f.player_id
                    and a.event_date = date(f.first_date, '+1 day')
        """

        result = session.execute(text(sql))
        return result

    def orm(self, session: Session) -> ChunkedIteratorResult:
        first_login = (
            select(
                Activity.player_id,
                func.min(Activity.event_date).label("first_date"),
            )
            .group_by(Activity.player_id)
            .subquery()
        )

        a = aliased(Activity)

        stmt = (
            select(
                func.round(
                    func.count(a.player_id) * 1.0 / func.count(),
                    2,
                ).label("fraction")
            )
            .select_from(first_login)
            .outerjoin(
                a,
                (a.player_id == first_login.c.player_id)
                & (a.event_date == func.date(first_login.c.first_date, "+1 day")),
            )
        )

        result = session.execute(stmt)
        return result


if __name__ == "__main__":
    with Session(engine) as session:
        activities = [
            {
                "player_id": 1,
                "device_id": 2,
                "event_date": "2016-03-01",
                "games_played": 5,
            },
            {
                "player_id": 1,
                "device_id": 2,
                "event_date": "2016-03-02",
                "games_played": 6,
            },
            {
                "player_id": 2,
                "device_id": 3,
                "event_date": "2017-06-25",
                "games_played": 1,
            },
            {
                "player_id": 3,
                "device_id": 1,
                "event_date": "2016-03-02",
                "games_played": 0,
            },
            {
                "player_id": 3,
                "device_id": 4,
                "event_date": "2018-07-03",
                "games_played": 5,
            },
        ]
        insert_data_and_commit(activities, Activity, session)
        print_tabulate_formatted_result(result=Solution().sql(session))