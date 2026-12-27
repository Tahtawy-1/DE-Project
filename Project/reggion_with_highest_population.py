# what is the region with highest population
df2 = df.groupby("region")["population"].sum()
highest = df2.idxmax()
print("highest region by population:",highest)