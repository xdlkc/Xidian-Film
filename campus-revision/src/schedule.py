# Output indices. Each interval includes its first frame and excludes its last.
primary=[(4032,4656),(5336,6024),(8150,8510),(8660,9076),(2184,2448)]
distant={
 (1978,2184):('north',),
 (3082,3229):('fast',),
 (3254,3690):('fast','activity'),
 (3796,4032):('fast','activity'),
 (4656,4708):('swim',),
 (4898,5112):('activity',),
 (6878,7398):('fast','activity'),
 (8072,8150):('swim','research'),
 (8510,8597):('swim',),
}
extra=list(distant)
shots=sorted(primary+extra)
for left,right in zip(shots,shots[1:]):assert left[1]<=right[0]
def closed_groups():
    windows=[]
    for first,end in shots:
        a=first//250*250
        b=min((end+249)//250*250,9504)
        if windows and windows[-1][1]>a:
            windows[-1]=(windows[-1][0],b)
        else:windows.append((a,b))
    return dict(windows)
intervals=closed_groups()
