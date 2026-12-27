# every region poplation
df['region population']= df.groupby('region')['population'].transform(sum)