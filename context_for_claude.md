import redshift_connector                                                               
                                                                                    
conn = redshift_connector.connect(                                                      
    host=<>,
    database=<>,                                                           
    port=<>,  
    user=<>,
    password=<>
)

cursor = conn.cursor()

#
cursor.execute(<>)
rows = cursor.fetchall()
for row in rows:
    print(row)

cursor.close()
conn.close()


--> instead of printing we want to get static single value here
and present it directly as a result without letting llm to process it.
