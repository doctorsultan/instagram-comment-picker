import requests,json,random,time,sys,os
NOPROXY={"http":None,"https":None}
os.system('cls' if os.name=='nt' else 'clear')
print("        Instagram Comment Picker")
print("By sultan community team")
ssid=input("[-] Enter Sessionid: ").strip()
sep="%3A" if "%3A" in ssid else ":"
idd=ssid.split(sep)[0]
cookie=f'sessionid={ssid}; ds_user_id={idd};'
post_or_reel=input("[+] Link: ").strip()
if "/reel/" in post_or_reel:
    shortcode=post_or_reel.split("/reel/")[1].split("/")[0].split("?")[0]
elif "/p/" in post_or_reel:
    shortcode=post_or_reel.split("/p/")[1].split("/")[0].split("?")[0]
else:
    print("Invalid Instagram post/reel URL.")
    sys.exit(1)
os.system('cls' if os.name=='nt' else 'clear')
def get_csrf(cookie,ua):
    r=requests.get("https://www.instagram.com/",headers={"user-agent":ua,"cookie":cookie},timeout=15,proxies=NOPROXY)
    return r.cookies.get("csrftoken","")
def fetch_comments(shortcode,cookie,post_url):
    ua="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36"
    csrf=get_csrf(cookie,ua)
    url="https://www.instagram.com/graphql/query/"
    headers={"accept":"*/*","accept-language":"en-US,en;q=0.8","user-agent":ua,"x-ig-app-id":"936619743392459","x-csrftoken":csrf,"x-requested-with":"XMLHttpRequest","referer":post_url.split("?")[0],"cookie":f"{cookie} csrftoken={csrf};"}
    params={"query_hash":"33ba35852cb50da46f5b5e889df7d159","variables":""}
    comments=[]
    after=""
    total=0
    fails=0
    while True:
        variables={"shortcode":shortcode,"first":50,"after":after}
        params["variables"]=json.dumps(variables,separators=(",",":"))
        try:
            r=requests.get(url,params=params,headers=headers,timeout=15,proxies=NOPROXY)
        except requests.RequestException:
            fails+=1
            if fails>3:
                print("\nNetwork error, giving up.")
                sys.exit(1)
            time.sleep(3*fails)
            continue
        if r.status_code==429:
            fails+=1
            if fails>3:
                print("\nRate limited, try again later.")
                sys.exit(1)
            time.sleep(5*fails)
            continue
        if r.status_code!=200:
            print("HTTP error:",r.status_code)
            sys.exit(1)
        fails=0
        try:
            data=r.json()
        except ValueError:
            print("\nSession expired or blocked by Instagram.")
            sys.exit(1)
        try:
            edge_block=data["data"]["shortcode_media"]["edge_media_to_comment"]
        except (KeyError,TypeError):
            print("Unexpected response from Instagram")
            sys.exit(1)
        for e in edge_block["edges"]:
            n=e["node"]
            owner=n.get("owner") or {}
            comments.append({"username":owner.get("username","unknown"),"text":n.get("text",""),"created_at":n.get("created_at",0)})
            total+=1
            sys.stdout.write(f"\r[+] Fetching comments [{total}]")
            sys.stdout.flush()
        page_info=edge_block["page_info"]
        if not page_info["has_next_page"]:
            break
        after=page_info["end_cursor"]
        time.sleep(random.uniform(0.4,0.9))
    sys.stdout.write(f"\r[+] Fetching comments [{total}]\n")
    sys.stdout.flush()
    comments.sort(key=lambda x:x["created_at"])
    return comments
def animate_choice(label,items,final_item,field="username",duration=2.0,delay=0.05):
    start=time.time()
    while time.time()-start<duration and items:
        t=random.choice(items)
        sys.stdout.write("\r"+label+" "+"@"+t[field]+"              ")
        sys.stdout.flush()
        time.sleep(delay)
    sys.stdout.write("\r"+label+" "+"@"+final_item[field]+"\n")
    sys.stdout.flush()
def main():
    print("[-] Fetching all comments from Instagram ..")
    comments=fetch_comments(shortcode,cookie,post_or_reel)
    if not comments:
        print("No comments found.")
        return

    unique_by_user={}
    for c in comments:
        if c["username"] not in unique_by_user:
            unique_by_user[c["username"]]=c
    unique_pool=list(unique_by_user.values())
    unique_order=[]
    unique_index=0
    while True:
        print("\n - Select mode:")
        print("  [1] Random pick (users may repeat)")
        print("  [2] Random pick (no repeat by username, one winner)")
        print("  [3] Random pick (no repeat by username, multiple winners)")
        print("  [4] Exit")
        choice=input("\n- Enter option number: ").strip()
        if choice=="1":
            item=random.choice(comments)
            print('\n')
            animate_choice("Winner:",comments,item,"username")

            print("Winner: @"+item["username"], end="\r")
            print("Comment:",item["text"])
            print("============================")
            return
        elif choice=="2":
            if not unique_order:
                unique_order=random.sample(unique_pool,len(unique_pool))
                unique_index=0
            if unique_index>=len(unique_order):
                print("All users have already been picked with no repetition.")
                continue
            item=unique_order[unique_index]
            unique_index+=1
            print('\n')
            animate_choice("Winner:",unique_pool,item,"username")

            print("Winner: @"+item["username"], end="\r")
            print("Comment:",item["text"])
            print("Remaining unique users:",len(unique_order)-unique_index)
            print("============================")
            return
        elif choice=="3":
            if not unique_order:
                unique_order=random.sample(unique_pool,len(unique_pool))
                unique_index=0
            remaining=len(unique_order)-unique_index
            if remaining<=0:
                print("All users have already been picked with no repetition.")
                continue
            try:
                n=int(input("- How many winners: ").strip())
            except ValueError:
                print("Invalid number.")
                continue
            if n<=0:
                print("Number must be greater than zero.")
                continue
            if n>remaining:
                n=remaining
                print("Only",remaining,"unique users remaining, using that number.")
            print('\n')
            for i in range(n):
                item=unique_order[unique_index]
                unique_index+=1
                
                animate_choice("Winner:",unique_pool,item,"username")

                print("Winner: @"+item["username"], end="\r")
                print("Comment:",item["text"])
                print("Remaining unique users:",len(unique_order)-unique_index)
                print("============================")
            return
        elif choice=="4":
            break
        else:
            print("Invalid option.")
if __name__=="__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelled.")
