from __future__ import annotations

from .models import RetrievedDocument


CHARACTERS = {
    "艾琳": {
        "element": "冰",
        "role": "主C",
        "rarity": "SSR",
        "strengths": ["爆发高", "对单输出强", "冻结体系适配度高"],
        "core_stats": ["暴击率", "暴击伤害", "攻击力"],
        "recommended_team": ["艾琳", "莱欧", "赛拉", "诺玛"],
        "materials": ["冰晶核心", "古代齿轮", "远征勋章"],
    },
    "莱欧": {
        "element": "火",
        "role": "副C/破盾",
        "rarity": "SR",
        "strengths": ["破盾快", "循环顺滑", "可兼顾副输出"],
        "core_stats": ["攻击力", "元素精通", "充能效率"],
        "recommended_team": ["莱欧", "艾琳", "诺玛", "白砂"],
        "materials": ["熔火外壳", "战术记录", "燃素结晶"],
    },
    "诺玛": {
        "element": "光",
        "role": "辅助/治疗",
        "rarity": "SSR",
        "strengths": ["持续治疗", "增伤稳定", "容错率高"],
        "core_stats": ["生命值", "充能效率", "治疗加成"],
        "recommended_team": ["诺玛", "艾琳", "莱欧", "白砂"],
        "materials": ["圣纹羽片", "净化之证", "远征勋章"],
    },
}


MATERIALS = {
    "冰晶核心": {
        "used_for": ["艾琳突破"],
        "sources": ["霜塔 3 层首领", "周常挑战 寒渊回响"],
        "tips": ["优先刷周常，体力效率更高", "首领掉落受世界等级影响"],
    },
    "古代齿轮": {
        "used_for": ["艾琳技能升级", "通用武器强化"],
        "sources": ["遗迹工厂", "委托商店", "活动兑换"],
        "tips": ["前期缺口大，建议保留活动兑换券", "工厂精英敌人掉率更高"],
    },
    "远征勋章": {
        "used_for": ["SSR 角色共通培养"],
        "sources": ["公会远征", "周活跃奖励"],
        "tips": ["公会远征优先级高", "周活跃记得打满"],
    },
}


WIKI_PAGES = [
    RetrievedDocument(
        source="wiki",
        title="艾琳角色总览",
        content="艾琳是冰属性爆发主C，依赖冻结和增伤辅助来打出高额对单伤害，培养重点是双暴和攻击词条。",
        tags=["角色", "培养", "艾琳"],
    ),
    RetrievedDocument(
        source="wiki",
        title="莱欧角色定位",
        content="莱欧是火属性副C兼破盾位，适合补足队伍的元素覆盖，并在短轴战斗中提供额外输出。",
        tags=["角色", "配队", "莱欧"],
    ),
    RetrievedDocument(
        source="wiki",
        title="诺玛辅助说明",
        content="诺玛提供持续治疗、攻击增益和一定的能量回复，是高难副本中通用性很强的辅助。",
        tags=["角色", "治疗", "诺玛"],
    ),
    RetrievedDocument(
        source="wiki",
        title="冰晶核心掉落",
        content="冰晶核心主要由霜塔首领和寒渊回响周常掉落，建议优先刷周常本以获得更高单次收益。",
        tags=["材料", "冰晶核心", "掉落"],
    ),
]


GUIDE_DOCS = [
    RetrievedDocument(
        source="guide",
        title="艾琳培养攻略",
        content="艾琳优先升级核心输出技能，装备选择双暴武器。队友优先考虑能提供冻结、增伤和充能支持的角色。",
        tags=["攻略", "培养", "艾琳"],
    ),
    RetrievedDocument(
        source="guide",
        title="开荒配队思路",
        content="前期开荒建议一名主C、一名破盾位、一名治疗、一名功能辅助。资源集中培养一队，避免平均分配。",
        tags=["攻略", "配队", "开荒"],
    ),
    RetrievedDocument(
        source="guide",
        title="材料规划建议",
        content="角色突破材料优先于技能材料，SSR 主C优先度最高。体力规划上先打周本，再补日常副本。",
        tags=["攻略", "材料", "规划"],
    ),
    RetrievedDocument(
        source="guide",
        title="寒渊回响通关说明",
        content="寒渊回响需要较强的对单输出和生存，推荐携带治疗和一名具备控制能力的角色来稳定节奏。",
        tags=["攻略", "副本", "寒渊回响"],
    ),
]
