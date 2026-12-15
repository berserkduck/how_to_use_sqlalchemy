"""
活动表 Activity：

+--------------+---------+
| Column Name  | Type    |
+--------------+---------+
| player_id    | int     |
| device_id    | int     |
| event_date   | date    |
| games_played | int     |
+--------------+---------+
在 SQL 中，表的主键是 (player_id, event_date)。
这张表展示了一些游戏玩家在游戏平台上的行为活动。
每行数据记录了一名玩家在退出平台之前，当天使用同一台设备登录平台后打开的游戏的数目（可能是 0 个）。



查询每位玩家 第一次登录平台的日期。

查询结果的格式如下所示：

Activity 表：
+-----------+-----------+------------+--------------+
| player_id | device_id | event_date | games_played |
+-----------+-----------+------------+--------------+
| 1         | 2         | 2016-03-01 | 5            |
| 1         | 2         | 2016-05-02 | 6            |
| 2         | 3         | 2017-06-25 | 1            |
| 3         | 1         | 2016-03-02 | 0            |
| 3         | 4         | 2018-07-03 | 5            |
+-----------+-----------+------------+--------------+

Result 表：
+-----------+-------------+
| player_id | first_login |
+-----------+-------------+
| 1         | 2016-03-01  |
| 2         | 2017-06-25  |
| 3         | 2016-03-02  |
+-----------+-------------+

"""

from sqlalchemy import String, Integer, select, text, func, ChunkedIteratorResult
from sqlalchemy.orm import Session, Mapped, mapped_column
from db import Base, engine
from utils import insert_data_and_commit, print_tabulate_formatted_result


class Activity(Base):
    __tablename__ = "activity"

    player_id: Mapped[int] = mapped_column(primary_key=True)
    device_id: Mapped[int] = mapped_column(Integer)
    event_date: Mapped[str] = mapped_column(String(50), primary_key=True)
    games_played: Mapped[int] = mapped_column(Integer)


Base.metadata.create_all(engine)


class Solution:
    def sql(self, session: Session) -> ChunkedIteratorResult:
        sql = "select player_id, min(event_date) as first_login from activity group by player_id"
        result = session.execute(text(sql))
        return result

    def orm(self, session: Session) -> ChunkedIteratorResult:
        fitst_login = func.min(Activity.event_date).label("first_login")
        stmt = select(Activity.player_id, fitst_login).group_by(Activity.player_id)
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
                "event_date": "2016-05-02",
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
        print_tabulate_formatted_result(result=Solution().orm(session))
