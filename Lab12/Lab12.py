# Лабораторная работа 12. Анализ зарплат в Data Science
# Данные: https://www.kaggle.com/datasets/arnabchaki/data-science-salaries-2023
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

# 1. Загрузка и проверка данных
folder = Path(__file__).resolve().parent
df = pd.read_csv(folder / "global_tech_salary.txt", sep="\t")
print("Первые пять строк:\n", df.head().to_string(index=False))
df.info()
print("\nОписательная статистика:\n", df.describe().round(2))
print("\nПропуски по столбцам:\n", df.isna().sum())
print("\nКоличество повторов:", df.duplicated().sum())
# Совпадающие строки сохраняем: разные сотрудники могут иметь одинаковые зарплаты.

# 2. Объединение и преобразование таблиц
df_pay = df[["salary", "salary_in_usd", "salary_currency"]]
df_meta = df.drop(columns=df_pay.columns)
df_merged = pd.concat([df_pay, df_meta], axis=1)
print("\nОбъединение по столбцам:\n", df_merged.head().to_string(index=False))

df_long = df.melt(
    id_vars=["job_title", "work_year", "salary_currency"],
    value_vars=["salary", "salary_in_usd"],
    var_name="salary_type", value_name="amount", ignore_index=False
).sort_index()
print("\nЗарплаты в длинном формате:\n", df_long.head(6))

levels = ["EN", "MI", "SE", "EX"]
sizes = ["S", "M", "L"]
pivot = df.pivot_table(values="salary_in_usd", index="experience_level",
                       columns="company_size", aggfunc="mean")
pivot = pivot.loc[levels, sizes]
print("\nСредняя зарплата по опыту и размеру компании, USD:\n", pivot.round())
stacked = pivot.stack()
print("\nПосле stack:\n", stacked.head(6))
print("\nПосле unstack:\n", stacked.unstack().round())

early = df[df["work_year"] <= 2021]
recent = df[df["work_year"] > 2021]
combined = pd.concat([early, recent]).sort_index()
print("\nОбъединение по строкам:", len(early), "+", len(recent), "=", len(combined))

# 3. Группировка и агрегирование
jobs = df.groupby("job_title")["salary_in_usd"].agg(["mean", "median", "count"])
jobs = jobs.sort_values("mean", ascending=False)
print("\nЗарплаты по должностям, USD:\n", jobs.round().to_string())

median_by_level = df.groupby("experience_level")["salary_in_usd"].median()
print("\nМедиана по уровню опыта, USD:\n", median_by_level.loc[levels])

countries = df.groupby("employee_residence")["salary_in_usd"].agg(["mean", "count"])
print("\nСтрана проживания с наибольшей средней зарплатой:\n", countries.nlargest(1, "mean"))
by_company = df.groupby(["experience_level", "company_size"])["salary_in_usd"]
print("\nЗарплаты по опыту и размеру компании:\n", by_company.agg(["mean", "median", "count"]).round())

# 4. Графики
plots = folder / "plots"
plots.mkdir(exist_ok=True)

df["salary_in_usd"].plot.hist(bins=30, edgecolor="white")
plt.title("Распределение годовых зарплат")
plt.xlabel("Зарплата, USD")
plt.ylabel("Число записей")
plt.savefig(plots / "01_distribution.png", bbox_inches="tight")
plt.close()

df.boxplot(column="salary_in_usd", by="experience_level")
plt.suptitle("")
plt.title("Зарплата по уровню опыта")
plt.xlabel("Уровень опыта")
plt.ylabel("Годовая зарплата, USD")
plt.savefig(plots / "02_experience.png", bbox_inches="tight")
plt.close()

top10 = jobs["mean"].head(10).sort_values()
top10.plot.barh(figsize=(9, 5))
plt.title("10 должностей с наибольшей средней зарплатой")
plt.xlabel("Средняя годовая зарплата, USD")
plt.ylabel("Должность")
plt.savefig(plots / "03_top_jobs.png", bbox_inches="tight")
plt.close()

for level in levels:
    group = df[df["experience_level"] == level]
    plt.scatter(group["remote_ratio"], group["salary_in_usd"], label=level, alpha=0.3)
plt.title("Зарплата и доля удалённой работы")
plt.xlabel("Доля удалённой работы, %")
plt.ylabel("Годовая зарплата, USD")
plt.xticks([0, 50, 100])
plt.legend(title="Опыт")
plt.savefig(plots / "04_remote_work.png", bbox_inches="tight")
plt.close()

plt.imshow(pivot / 1000, cmap="YlOrRd", aspect="auto")
plt.colorbar(label="Средняя зарплата, тыс. USD")
plt.xticks(range(len(sizes)), sizes)
plt.yticks(range(len(levels)), levels)
for i, level in enumerate(levels):
    for j, size in enumerate(sizes):
        value = pivot.loc[level, size] / 1000
        plt.text(j, i, f"{value:.0f}", ha="center", va="center",
                 color="white" if value > 145 else "black")
plt.title("Средняя зарплата по опыту и размеру компании")
plt.xlabel("Размер компании")
plt.ylabel("Уровень опыта")
plt.savefig(plots / "05_company_size.png", bbox_inches="tight")
plt.close()

# 5. Изменение средней зарплаты по годам
df["work_year"] = pd.to_datetime(df["work_year"], format="%Y")
yearly = df.groupby(df["work_year"].dt.year)["salary_in_usd"].agg(["mean", "count"])
yearly["growth_pct"] = yearly["mean"].pct_change() * 100
print("\nСредняя зарплата (USD), число записей и рост к предыдущему году (%):")
print(yearly.round(2).to_string(na_rep="—"))

plt.plot(yearly.index, yearly["mean"], marker="o")
plt.title("Средняя годовая зарплата специалистов по данным")
plt.xticks(yearly.index)
plt.xlabel("Год")
plt.ylabel("Средняя зарплата, USD")
plt.grid(axis="y")
plt.savefig(plots / "06_yearly_trend.png", bbox_inches="tight")
plt.close()

# Выводы по выборке за 2020–2023 годы
print("\nМедиана у начинающих — 70 000 USD, у экспертов и руководителей — 196 000 USD.")
print("Наибольший годовой рост средней зарплаты пришёлся на 2022 год (+41,72 %).")
print("Израиль лидирует по средней зарплате, но представлен одной записью.")
print("Все шесть графиков сохранены в папку", plots)
