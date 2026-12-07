"""Conservative generated C statement layout, without changing C tokens."""
def format_generated_c(source):
    out=[]; i=0; n=len(source); mode='code'; depth=0; line_start=True
    while i<n:
        c=source[i]; nxt=source[i+1] if i+1<n else ''
        if mode=='code':
            if c=='"' or c=="'": mode=c
            elif c=='/' and nxt=='/': mode='line_comment'
            elif c=='/' and nxt=='*': mode='block_comment'
            elif c=='(': depth+=1
            elif c==')': depth=max(0,depth-1)
            out.append(c)
            if c==';' and depth==0 and nxt not in ('\n','\r'):
                out.append('\n')
        elif mode in ('"',"'"):
            out.append(c)
            if c=='\\' and i+1<n: i+=1;out.append(source[i])
            elif c==mode:mode='code'
        elif mode=='line_comment':
            out.append(c)
            if c=='\n':mode='code'
        else:
            out.append(c)
            if c=='*' and nxt=='/':i+=1;out.append('/');mode='code'
        i+=1
    return ''.join(out)
