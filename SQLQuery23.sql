create table product_category(
   category_name varchar(100) primary key,
    category_name_english varchar(100) )

insert into product_category( 
    category_name , category_name_english)
select product_category_name ,product_category_name_english
     from product_category_name_translation




select geolocation_zip_code_prefix ,count(*) as count_row , 
      count(distinct geolocation_city) as cities , count(distinct geolocation_lat) as latitudes , count(distinct geolocation_lng) as
         longitudes
         from olist_geolocation_dataset group by geolocation_zip_code_prefix  having count(*) >1;







select geolocation_city , count(distinct geolocation_zip_code_prefix) as  zip_codes
                    from olist_geolocation_dataset  group by geolocation_city order by  zip_codes desc






SELECT 
    geolocation_zip_code_prefix,
    AVG(geolocation_lat) AS latitude,
    AVG(geolocation_lng) AS longitude,
    MAX(geolocation_city) AS city,
    MAX(geolocation_state) AS state
    into clean_geolocation
FROM olist_geolocation_dataset
GROUP BY geolocation_zip_code_prefix;

ALTER TABLE clean_geolocation 
ADD PRIMARY KEY (geolocation_zip_code_prefix);














      



