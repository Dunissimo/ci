ARG BASE_IMAGE=mcr.microsoft.com/dotnet/aspnet:10.0
FROM ${BASE_IMAGE}
WORKDIR /app
COPY out/publish/ ./
ENV ASPNETCORE_URLS=http://+:8080
EXPOSE 8080
USER 10001:10001
ENTRYPOINT ["dotnet", "Web.dll"]
