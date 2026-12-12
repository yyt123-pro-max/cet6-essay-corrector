"""
演示数据：没有配置 DeepSeek API Key 时，用这份内置结果展示完整界面。

正式使用时可以删除本文件，并去掉 app.py 里对应的演示分支。
"""

# 一篇带有典型六级写作错误的样例作文（可直接点"载入示例"填进输入框）
SAMPLE_ESSAY = """With the rapid development of technology, online learning have become more and more popular among college students. Many people think it is convenient, and as for me, I also agree this view.

First, online learning can save our time. We don't need to go to classroom, so we can study at home. Second, there are many resource on the internet, we can choose what we like. What's more, online learning is more cheaper than traditional class.

However, every coin has two sides. Online learning also have some disadvantage. For example, some students can't focus on study when they are alone. Besides, we may be disturbed by the game and video.

In a word, we should make good use of online learning, and try to avoid its shortcoming. Only in this way can we improve ourself efficiently."""


DEMO_RESULT = {
    "score": 71,
    "dimensions": {"content": 78, "language": 62, "structure": 74},
    "comment": (
        "内容切题，观点明确，四段式结构完整，衔接词使用基本到位。问题集中在语言准确性："
        "主谓一致、可数名词单复数、比较级叠加、动词搭配等基础错误偏多，个别句子还有逗号粘连。"
        "把这些改掉、再升级一部分词汇，分数可以稳稳站到 80 以上。"
    ),
    "errors": [
        {
            "original": "online learning have become",
            "correction": "online learning has become",
            "type": "语法",
            "explanation": "online learning 是不可数名词，作主语时谓语要用单数 has。",
        },
        {
            "original": "I also agree this view",
            "correction": "I also agree with this view",
            "type": "搭配",
            "explanation": "agree 表示“同意某观点”时是不及物动词，后面要加介词 with。",
        },
        {
            "original": "save our time",
            "correction": "save us time / save time",
            "type": "搭配",
            "explanation": "save 表示“省下时间给某人”可接双宾语，或直接用 save time 更简洁。",
        },
        {
            "original": "go to classroom",
            "correction": "go to the classroom",
            "type": "语法",
            "explanation": "classroom 是可数名词单数，前面需要限定词，泛指上课地点用 the。",
        },
        {
            "original": "there are many resource",
            "correction": "there are many resources",
            "type": "语法",
            "explanation": "many 只能修饰可数名词复数，resource 要变成 resources。",
        },
        {
            "original": "more cheaper",
            "correction": "much cheaper",
            "type": "语法",
            "explanation": "cheaper 已经是比较级，不能再加 more；要强调程度用 much。",
        },
        {
            "original": "also have some disadvantage",
            "correction": "also has some disadvantages",
            "type": "语法",
            "explanation": "主语 online learning 是单数，谓语用 has；some 后接可数名词复数。",
        },
        {
            "original": "focus on study",
            "correction": "focus on studying",
            "type": "搭配",
            "explanation": "focus on 后面接名词或动名词，studying 才符合英语习惯。",
        },
        {
            "original": "the game and video",
            "correction": "games and videos",
            "type": "语法",
            "explanation": "泛指一类事物时用复数，不需要加定冠词 the。",
        },
        {
            "original": "improve ourself",
            "correction": "improve ourselves",
            "type": "语法",
            "explanation": "主语是 we，反身代词要用复数形式 ourselves。",
        },
        {
            "original": "there are many resource on the internet, we can choose what we like",
            "correction": "there are many resources on the internet, from which we can choose what we like",
            "type": "句式",
            "explanation": "两个完整句子之间用逗号连接是逗号粘连，可改成从句或用分号断开。",
        },
    ],
    "polished": (
        "With the rapid advancement of technology, online learning has gained increasing "
        "popularity among college students. While many people regard it as a convenient option, "
        "I am inclined to share this view, albeit with certain reservations.\n\n"
        "To begin with, online learning spares us the trouble of commuting: instead of travelling "
        "to the classroom, we can study in the comfort of our own homes, which makes far more "
        "efficient use of our time. Moreover, the Internet provides a vast array of resources, "
        "allowing us to select the materials that best suit our interests. In addition, online "
        "courses tend to be considerably more affordable than traditional ones.\n\n"
        "However, every coin has two sides, and online learning is not without its drawbacks. "
        "Some students find it difficult to stay focused when studying alone, and the temptation "
        "of games and short videos can easily distract them from their academic work.\n\n"
        "In conclusion, we should make the most of online learning while trying to avoid its "
        "shortcomings. Only in this way can we improve ourselves both efficiently and steadily."
    ),
    "vocabulary": [
        {
            "basic": "more and more popular",
            "advanced": "increasingly popular / gaining ground",
            "example": "Online courses have become increasingly popular on campus.",
        },
        {
            "basic": "save our time",
            "advanced": "make more efficient use of our time",
            "example": "Digital tools help us make more efficient use of our time.",
        },
        {
            "basic": "many resources",
            "advanced": "a vast array of resources / a wealth of resources",
            "example": "The library offers a wealth of resources for language learners.",
        },
        {
            "basic": "very cheap",
            "advanced": "considerably more affordable",
            "example": "Online courses are considerably more affordable than private tutoring.",
        },
        {
            "basic": "every coin has two sides",
            "advanced": "a double-edged sword",
            "example": "Technology is a double-edged sword in language learning.",
        },
        {
            "basic": "disadvantage",
            "advanced": "drawbacks / limitations",
            "example": "We should be aware of the drawbacks of remote study.",
        },
        {
            "basic": "in a word",
            "advanced": "to sum up / in conclusion",
            "example": "To sum up, balance matters more than convenience.",
        },
        {
            "basic": "make good use of",
            "advanced": "make the most of / capitalise on",
            "example": "Students should make the most of campus facilities.",
        },
    ],
    "outline": [
        "开头用“现象 + 观点”起笔，避开 more and more 这类模板句，可以换成 gaining ground、is sweeping across campuses。",
        "主体段用 To begin with / Moreover / In addition 替代 First / Second / What's more，层次更清楚。",
        "每个分论点后面补一句具体解释或例子（通勤时间、录播可回看），避免只有结论没有论证。",
        "让步段用 Admittedly... Nevertheless... 结构，思辨感更强，也更容易拿内容分。",
        "结尾用 Only in this way can... 倒装收束，并回扣主题词，呼应开头。",
    ],
}
