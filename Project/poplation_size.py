#population size
df['population category'] = 'Small'

df.loc[df['population'] >= 10000000, 'population category'] = 'Medium'

df.loc[df['population'] >= 50000000, 'population category'] = 'Large'

df.loc[df['population'] >= 100000000, 'population category'] = 'Very Large'