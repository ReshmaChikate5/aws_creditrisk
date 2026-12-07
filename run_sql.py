import sys, time, boto3


athena=boto3.Session(profile_name="creditrisk").client("athena", region_name="ap-southeast-2")


def run(sql,db="credit_risk", workgroup="creditrisk"):
    qid=athena.start_query_execution(
        QueryString=sql,
        QueryExecutionContext={"Database":db},
        WorkGroup=workgroup
    )["QueryExecutionId"]
    while True:
        q=athena.get_query_execution(QueryExecutionId=qid)["QueryExecution"]
        state=q["Status"]["State"]
        if state in ["SUCCEEDED","FAILED","CANCELLED"]:
            break
        time.sleep(1)
    scanned=q["Statistics"].get("DataScannedInBytes", 0)
    print(f"{state} - {scanned/1e9:.3f} GB, about ${scanned/1e12*5:.4f}")
    if state!="SUCCEEDED":
        raise RuntimeError(f"Query failed: {q['Status']['StateChangeReason']}")
    return qid

if __name__=="__main__":
    for statement in open(sys.argv[1]).read().split(";"):
        if statement.strip():
            print(statement)
            run(statement)