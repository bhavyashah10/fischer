arr=[1,2,3,5]
a=len(arr)
for i in range(0,a,1):
    if arr[i]==a:
        break
    elif arr[i]-arr[i-1]>1:
        print(arr[i]-1)