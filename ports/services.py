"""Service name mapping for common ports."""
from collections import OrderedDict

TCP_SERVICES = OrderedDict([(7,"Echo"),(20,"FTP-Data"),(21,"FTP"),(22,"SSH"),(23,"Telnet"),(25,"SMTP"),(53,"DNS"),(69,"TFTP"),(80,"HTTP"),(88,"Kerberos"),(110,"POP3"),(111,"RPC"),(123,"NTP"),(135,"RPC-EPMap"),(137,"NetBIOS-NS"),(138,"NetBIOS-DGM"),(139,"NetBIOS-SSN"),(143,"IMAP"),(161,"SNMP"),(162,"SNMP-Trap"),(179,"BGP"),(194,"IRC"),(389,"LDAP"),(443,"HTTPS"),(445,"SMB"),(465,"SMTPS"),(514,"Syslog"),(515,"LPD"),(554,"RTSP"),(587,"SMTP-Submission"),(636,"LDAPS"),(873,"Rsync"),(993,"IMAPS"),(995,"POP3S"),(1080,"SOCKS"),(1433,"MSSQL"),(1521,"Oracle"),(1723,"PPTP"),(1883,"MQTT"),(2049,"NFS"),(2082,"cPanel"),(2083,"cPanel-SSL"),(2181,"ZooKeeper"),(2375,"Docker"),(2376,"Docker-TLS"),(3128,"Squid"),(3306,"MySQL"),(3389,"RDP"),(3690,"SVN"),(4369,"Erlang-EPMD"),(4444,"Metasploit"),(4848,"GlassFish"),(5353,"mDNS"),(5432,"PostgreSQL"),(5672,"RabbitMQ"),(5900,"VNC"),(5984,"CouchDB"),(5985,"WinRM-HTTP"),(5986,"WinRM-HTTPS"),(6379,"Redis"),(6443,"K8s-API"),(7001,"WebLogic"),(8000,"HTTP-Alt-8000"),(8009,"AJP"),(8080,"HTTP-Alt-8080"),(8443,"HTTPS-Alt"),(8888,"HTTP-Alt-8888"),(9000,"SonarQube"),(9042,"Cassandra"),(9092,"Kafka"),(9200,"Elasticsearch"),(9300,"Elasticsearch-Node"),(10000,"Webmin"),(11211,"Memcached"),(15672,"RabbitMQ-Mgmt"),(27017,"MongoDB"),(28017,"MongoDB-Web"),(50000,"SAP"),(50070,"Hadoop-NameNode"),(61616,"ActiveMQ")])
UDP_SERVICES = OrderedDict([(53,"DNS"),(67,"DHCP-Server"),(68,"DHCP-Client"),(69,"TFTP"),(123,"NTP"),(161,"SNMP"),(162,"SNMP-Trap"),(500,"IKE"),(514,"Syslog"),(520,"RIP"),(1900,"UPnP"),(5353,"mDNS")])

def get_service_name(port: int, protocol: str = "tcp") -> str:
    if protocol.lower() == "udp":
        return UDP_SERVICES.get(port, TCP_SERVICES.get(port, "Unknown"))
    return TCP_SERVICES.get(port, "Unknown")

def get_common_ports(protocol: str = "tcp") -> list:
    if protocol.lower() == "udp":
        return sorted(UDP_SERVICES.keys())
    return sorted(TCP_SERVICES.keys())
