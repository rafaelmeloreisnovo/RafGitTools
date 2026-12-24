"""One foreground lab session: authenticated dispatch and local browser console."""
import argparse,getpass,threading
import run,middleware,lab_console,drive_outbox
from supabase_session import Api,owner_state

def serve(api,owner,minutes,interval,port,model_port=None,model=None,drive=None,folder=None):
    run.require(1<=minutes<=120 and 10<=interval<=60,'session bounds')
    run.require(1024<=port<=65535 or port==0,'console port')
    run.require((model_port is None)==(model is None),'model configuration')
    run.require((drive is None)==(folder is None),'Drive configuration')
    state=owner_state(owner)
    if drive is not None:drive_outbox.private_folder(drive,folder)
    server,token=lab_console.make_server(state,port,model_port,model)
    worker=threading.Thread(target=server.serve_forever,daemon=True)
    worker.start()
    try:
        print('AUTH_UID',owner,flush=True)
        print(f'CONSOLE http://127.0.0.1:{server.server_port}/#{token}',flush=True)
        if drive is None:middleware.watch(api,owner,state,minutes,interval)
        else:middleware.watch(api,owner,state,minutes,interval,on_return=lambda job:drive_outbox.sync_job(api,drive,folder,owner,state,job))
    finally:
        server.shutdown();server.server_close();worker.join(timeout=5)

def main():
    p=argparse.ArgumentParser();p.add_argument('--authorize-session',action='store_true');p.add_argument('--minutes',type=int,default=30);p.add_argument('--interval',type=int,default=15);p.add_argument('--port',type=int,default=8765);p.add_argument('--model-port',type=int);p.add_argument('--model');p.add_argument('--drive-folder');a=p.parse_args()
    run.require(a.authorize_session,'explicit local consent required')
    run.require(1<=a.minutes<=120 and 10<=a.interval<=60 and 1024<=a.port<=65535,'session bounds')
    run.require((a.model_port is None)==(a.model is None),'model configuration')
    api=Api(input('Supabase project ref: ').strip(),getpass.getpass('Publishable key: ').strip())
    owner=api.login(input('Supabase Auth email: ').strip(),getpass.getpass('Password: '))
    drive=drive_outbox.Drive(getpass.getpass('Short-lived Drive OAuth token: ')) if a.drive_folder else None
    serve(api,owner,a.minutes,a.interval,a.port,a.model_port,a.model,drive,a.drive_folder)
if __name__=='__main__':main()
